#!/usr/bin/env python3
"""QC gate for a brand kit (1_Brand/Brand_Kit_vX.Y/) and its Brand Profile.

Usage:
    python3 check_kit.py 1_Brand/Brand_Kit_v1.0 [--profile 1_Brand/Brand_Profile_v1.0.md] [--json]
    python3 check_kit.py --contrast "#5C574F" "#FFFFFF" ["#FFFFFF" "#B34E33" ...] [--suggest]

Kit mode checks
  - location (never inside 0_Source/), versioned folder name, required files
  - template leftovers: <placeholder>, YYYY-MM-DD, #XXXXXX
  - contrast from assets/brand-tokens.css (WCAG 2.x): text on background and surface
    >= 4.5:1, muted text, text on primary/accent, video caption text on caption box
  - logo file present in assets/logo/, every referenced file path exists
  - claims whitelist: every claim has a source (copy-voice.md + Brand Profile section 7)
  - STYLE BLOCK: present, no NEGATIVE BLOCK term used without a negation, no generic
    "AI-slop" prompt words, HEX values exist in the tokens, same text as in the profile
  - [ASUMSI] tags still waiting for owner approval (and none inside code blocks,
    because those blocks are pasted into prompts)
  - no API keys, tokens or passwords stored in the kit

Verdict: SIAP FINAL (exit 0) only when there is no FAIL and no open [ASUMSI].
Otherwise DRAFT or BELUM LOLOS (exit 1). Read-only. Standard library, Python 3.8+.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import re
import sys
from pathlib import Path

REQUIRED = [
    "README.md",
    "01-general/brand-guidelines.md",
    "02-image-generation/image-generation-brandkit.md",
    "03-video/video-brandkit.md",
    "04-copywriting/copy-voice.md",
    "assets/brand-tokens.css",
]
LOGO_EXT = {".svg", ".png", ".jpg", ".jpeg", ".webp", ".pdf", ".ai", ".eps"}
SLOP_WORDS = ["stunning", "breathtaking", "masterpiece", "award-winning", "award winning", "8k", "4k",
              "ultra realistic", "ultra-realistic", "hyperrealistic", "hyper-realistic", "trending on artstation",
              "best quality", "highly detailed", "octane render", "unreal engine", "epic", "perfect"]
NEGATIONS = re.compile(r"\b(no|not|without|avoid|never|free of|tanpa|jangan|bukan)\b", re.I)
SECRET_PATTERNS = [
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"(?i)\b(api[_-]?key|secret|password|passwd|kata sandi|access[_-]?token)\b\s*[:=]\s*\S{6,}"),
]
ASUMSI_RE = re.compile(r"\[ASUMSI\b[^\]]*\]")
APPROVED_RE = re.compile(r"\[DISETUJUI\b[^\]]*\]")
PLACEHOLDER_RE = re.compile(r"<(?!https?://|!--)[^\s<>!/=][^<>\n]{0,80}>")


# ---------------------------------------------------------------- colour helpers
def parse_hex(value: str):
    v = value.strip().lower()
    if v in ("white", "#fff", "#ffffff"):
        return (255, 255, 255)
    if v == "black":
        return (0, 0, 0)
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", v)
    if m:
        hx = m.group(1)
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        return tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
    m = re.fullmatch(r"rgb\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)\s*\)", v)
    if m:
        return tuple(min(255, int(x)) for x in m.groups())
    return None


def _lin(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def contrast(a, b) -> float:
    """WCAG 2.x: (L1 + 0.05) / (L2 + 0.05), L = 0.2126 R + 0.7152 G + 0.0722 B (linear sRGB)."""
    la = 0.2126 * _lin(a[0]) + 0.7152 * _lin(a[1]) + 0.0722 * _lin(a[2])
    lb = 0.2126 * _lin(b[0]) + 0.7152 * _lin(b[1]) + 0.0722 * _lin(b[2])
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def hexs(rgb) -> str:
    return "#%02X%02X%02X" % rgb


def suggest(fg, bg, target=4.5):
    """Darken or lighten fg (keeping its hue roughly) until it reaches target on bg."""
    bg_light = contrast(bg, (0, 0, 0)) > contrast(bg, (255, 255, 255))
    for step in range(1, 101):
        t = step / 100.0
        if bg_light:
            cand = tuple(int(round(c * (1 - t))) for c in fg)
        else:
            cand = tuple(int(round(c + (255 - c) * t)) for c in fg)
        if contrast(cand, bg) >= target:
            return cand
    return (0, 0, 0) if bg_light else (255, 255, 255)


# ---------------------------------------------------------------- markdown helpers
def md_lines(text: str):
    """Yield (line_no, line, in_fence)."""
    fence = None
    for i, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m.group(1)[0]
                yield i, line, True
                continue
            if m.group(1)[0] == fence:
                fence = None
                yield i, line, True
                continue
        yield i, line, fence is not None


def strip_inline_code(line: str) -> str:
    return re.sub(r"`[^`]*`", "", line)


def block_after_heading(text: str, keyword: str):
    """Content of the first fenced block after a heading containing keyword."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.lstrip().startswith("#") and keyword.lower() in line.lower():
            body, inside = [], False
            for nxt in lines[i + 1:]:
                if re.match(r"^\s*(`{3,}|~{3,})", nxt):
                    if inside:
                        return "\n".join(body).strip()
                    inside = True
                    continue
                if inside:
                    body.append(nxt)
                elif nxt.lstrip().startswith("#"):
                    break
            return "\n".join(body).strip() if body else ""
    return None


def section(text: str, heading_re: str):
    lines = text.splitlines()
    out, on, level = [], False, 0
    for line in lines:
        m = re.match(r"^(#+)\s+(.*)", line)
        if m:
            if on and len(m.group(1)) <= level:
                break
            if not on and re.search(heading_re, m.group(2), re.I):
                on, level = True, len(m.group(1))
                continue
        if on:
            out.append(line)
    return out if on else None


def table_rows(lines):
    rows = [ln for ln in lines if ln.strip().startswith("|")]
    if not rows:
        return [], []
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    header = cells[0]
    data = [r for r in cells[1:] if not all(re.fullmatch(r":?-{2,}:?", c or "--") for c in r)]
    return header, data


# ---------------------------------------------------------------- checks
class Report:
    def __init__(self):
        self.rows = []
        self.asumsi = []
        self.approved = 0
        self.assets = []

    def add(self, item, status, detail):
        self.rows.append({"item": item, "status": status, "detail": detail})

    @property
    def fails(self):
        return [r for r in self.rows if r["status"] == "FAIL"]


def find_profile(kit: Path, explicit: str | None):
    if explicit:
        return Path(explicit)
    m = re.search(r"_v(\d+\.\d+)$", kit.name)
    if m:
        same = kit.parent / f"Brand_Profile_v{m.group(1)}.md"
        if same.is_file():
            return same
    profiles = sorted(kit.parent.glob("Brand_Profile_v*.md"),
                      key=lambda p: [int(x) for x in re.findall(r"\d+", p.stem)])
    return profiles[-1] if profiles else None


def check_tokens(rep: Report, css_path: Path):
    raw = css_path.read_text(encoding="utf-8", errors="replace")
    css = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
    tokens = {}
    for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", css):
        tokens.setdefault(name, value.strip())

    def resolve(name, depth=0):
        v = tokens.get(name)
        if v is None or depth > 6:
            return None
        m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*([^)]+))?\)", v)
        if m:
            return resolve(m.group(1), depth + 1) or (parse_hex(m.group(2)) if m.group(2) else None)
        return parse_hex(v)

    pairs = [
        ("--color-text", "--color-bg", "teks utama di latar utama", True, False),
        ("--color-text", "--color-surface", "teks utama di panel/permukaan", False, False),
        ("--color-text-muted", "--color-bg", "teks sekunder di latar utama", False, True),
        ("--color-on-primary", "--color-primary", "teks di atas primary (tombol)", False, True),
        ("--color-on-accent", "--color-accent", "teks di atas aksen", False, True),
        ("--caption-text", "--caption-bg", "caption video di kotak caption", False, False),
    ]
    for fg_name, bg_name, label, required, large_ok in pairs:
        fg, bg = resolve(fg_name), resolve(bg_name)
        if fg is None or bg is None:
            if required:
                rep.add(f"Kontras: {label}", "FAIL",
                        f"token {fg_name} / {bg_name} belum ada atau bukan HEX di brand-tokens.css")
            elif fg_name in tokens or bg_name in tokens:
                rep.add(f"Kontras: {label}", "WARN", f"{fg_name} / {bg_name} tidak bisa dibaca sebagai HEX")
            continue
        ratio = contrast(fg, bg)
        detail = f"{hexs(fg)} di {hexs(bg)} = {ratio:.2f}:1"
        if ratio >= 4.5:
            rep.add(f"Kontras: {label}", "PASS", detail + " (min 4.5:1)")
        elif ratio >= 3 and large_ok:
            rep.add(f"Kontras: {label}", "WARN",
                    detail + " → hanya untuk teks besar/tebal (≥ 24 px, atau ≥ 18.7 px bold). "
                    f"Untuk teks biasa pakai {hexs(suggest(fg, bg))}")
        else:
            rep.add(f"Kontras: {label}", "FAIL",
                    detail + f" < 4.5:1. Saran warna teks: {hexs(suggest(fg, bg))}")
    hexes = {h.upper() for h in re.findall(r"#[0-9a-fA-F]{6}\b", css)}
    return hexes


def check_style_block(rep: Report, img_md: Path, token_hexes: set, profile_text: str | None):
    text = img_md.read_text(encoding="utf-8", errors="replace")
    style = block_after_heading(text, "STYLE BLOCK")
    negative = block_after_heading(text, "NEGATIVE BLOCK")
    if not style:
        rep.add("STYLE BLOCK", "FAIL", "tidak ditemukan / kosong di 02-image-generation (heading 'STYLE BLOCK' + blok kode)")
        return
    if negative is None or not negative.strip():
        rep.add("NEGATIVE BLOCK", "FAIL", "tidak ditemukan / kosong di 02-image-generation")
        negative = ""
    low = style.lower()
    conflicts = []
    terms = [t.strip().lower() for t in re.split(r"[,\n;]", negative) if len(t.strip()) >= 3]
    for term in terms:
        for m in re.finditer(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", low):
            clause_start = max(low.rfind(".", 0, m.start()), low.rfind("\n", 0, m.start()), 0)
            if not NEGATIONS.search(low[clause_start:m.start()]):
                conflicts.append(term)
                break
    if conflicts:
        rep.add("STYLE BLOCK vs NEGATIVE", "FAIL",
                "STYLE BLOCK memakai kata yang dilarang NEGATIVE BLOCK: " + ", ".join(sorted(set(conflicts))))
    else:
        rep.add("STYLE BLOCK vs NEGATIVE", "PASS", f"{len(terms)} kata negatif, tidak ada yang bentrok")
    slop = [w for w in SLOP_WORDS if re.search(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", low)]
    if slop:
        rep.add("STYLE BLOCK kata generik", "WARN",
                "kata 'AI-slop' tidak menambah arah visual, ganti dengan deskripsi spesifik: " + ", ".join(slop))
    style_hex = {h.upper() for h in re.findall(r"#[0-9a-fA-F]{6}\b", style)}
    missing = sorted(style_hex - token_hexes)
    if missing:
        rep.add("STYLE BLOCK palet", "WARN", "HEX di STYLE BLOCK tidak ada di brand-tokens.css: " + ", ".join(missing))
    elif style_hex:
        rep.add("STYLE BLOCK palet", "PASS", f"{len(style_hex)} HEX, semua ada di tokens")
    if profile_text is not None:
        p_style = block_after_heading(profile_text, "STYLE BLOCK")
        norm = lambda s: " ".join((s or "").split())  # noqa: E731
        if not p_style:
            rep.add("Profile STYLE BLOCK", "FAIL", "Brand Profile §4 belum berisi STYLE BLOCK")
        elif norm(p_style) != norm(style):
            rep.add("Profile STYLE BLOCK", "WARN", "STYLE BLOCK di Brand Profile beda dengan kit; samakan (salin persis)")
        else:
            rep.add("Profile STYLE BLOCK", "PASS", "sama persis dengan kit")


def check_claims(rep: Report, copy_md: Path, profile_text: str | None):
    text = copy_md.read_text(encoding="utf-8", errors="replace")
    sec = section(text, r"whitelist")
    if sec is None:
        rep.add("Klaim (whitelist)", "FAIL", "bagian 'Whitelist klaim' tidak ada di 04-copywriting/copy-voice.md")
        return
    header, data = table_rows(sec)
    src_idx = next((i for i, h in enumerate(header) if "sumber" in h.lower()), 1)
    claims, bad = 0, []
    for row in data:
        claim = row[0] if row else ""
        if not claim or all(not c for c in row):
            continue
        claims += 1
        src = row[src_idx] if src_idx < len(row) else ""
        if not src or src in ("-", "?") or re.search(r"asumsi|butuh|belum|todo|<", src, re.I):
            bad.append(claim[:50])
    if bad:
        rep.add("Klaim (whitelist)", "FAIL", f"{len(bad)} klaim tanpa sumber: " + "; ".join(bad[:5]))
    elif claims:
        rep.add("Klaim (whitelist)", "PASS", f"{claims} klaim, semua bersumber")
    else:
        rep.add("Klaim (whitelist)", "WARN", "belum ada klaim. Copy hanya boleh memakai fakta produk yang terlihat.")
    if profile_text is not None:
        psec = section(profile_text, r"^7\.|klaim")
        if psec is None:
            rep.add("Profile klaim §7", "FAIL", "bagian klaim tidak ditemukan di Brand Profile")
            return
        pbad = []
        for line in psec:
            s = line.strip()
            if not s.startswith("- "):
                continue
            if re.search(r"(belum|tidak) ada klaim", s, re.I):
                continue
            m = re.search(r"sumber\s*:\s*(.+)$", s, re.I)
            if not m or not m.group(1).strip(" `-") or re.search(r"asumsi|butuh|<", m.group(1), re.I):
                pbad.append(s[2:52])
        if pbad:
            rep.add("Profile klaim §7", "FAIL", f"{len(pbad)} klaim tanpa sumber: " + "; ".join(pbad[:5]))
        else:
            rep.add("Profile klaim §7", "PASS", "setiap klaim menyebut sumber")


def scan_text_files(rep: Report, files, kit: Path, studio_root: Path | None):
    placeholders, fenced_asumsi, secrets, missing_paths = [], [], [], []
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        rel = f.relative_to(kit) if kit in f.parents else f.name
        is_md = f.suffix.lower() == ".md"
        lines = md_lines(text) if is_md else ((i, ln, False) for i, ln in enumerate(text.splitlines(), 1))
        for no, line, fenced in lines:
            if any(pat.search(line) for pat in SECRET_PATTERNS):
                secrets.append(f"{rel}:{no}")
            plain = strip_inline_code(line) if is_md else line
            for m in ASUMSI_RE.finditer(plain):
                if fenced:
                    fenced_asumsi.append(f"{rel}:{no}")
                else:
                    rep.asumsi.append({"where": f"{rel}:{no}", "text": line.strip()[:140]})
            rep.approved += len(APPROVED_RE.findall(plain))
            if is_md:
                if PLACEHOLDER_RE.search(line if fenced else plain) or "YYYY-MM-DD" in plain or \
                        re.search(r"#X{6}\b", line):
                    placeholders.append(f"{rel}:{no}")
                if not fenced:
                    for ref in re.findall(r"`([^`\s]+)`", line):
                        if "/" not in ref or "://" in ref or "*" in ref or "<" in ref or "X.Y" in ref:
                            continue
                        if not re.search(r"\.[A-Za-z0-9]{2,5}$", ref) or ref.endswith(".py"):
                            continue
                        clean = ref.lstrip("./") if ref.startswith("./") else ref
                        bases = [f.parent, kit] + ([studio_root] if studio_root else [])
                        if not any((b / clean).exists() for b in bases):
                            missing_paths.append(f"{rel}:{no} `{ref}`")
    if placeholders:
        rep.add("Sisa template", "FAIL", f"{len(placeholders)} baris masih berisi <isian>/YYYY-MM-DD/#XXXXXX: "
                + ", ".join(placeholders[:6]) + (" …" if len(placeholders) > 6 else ""))
    else:
        rep.add("Sisa template", "PASS", "tidak ada isian template tersisa")
    if fenced_asumsi:
        rep.add("Tanda di blok kode", "FAIL", "tanda [ASUMSI] di dalam blok kode akan ikut tertempel ke prompt; "
                "pindahkan ke baris status di bawah blok: " + ", ".join(fenced_asumsi[:5]))
    if secrets:
        rep.add("Rahasia", "FAIL", "kemungkinan API key/token/password tersimpan, hapus: " + ", ".join(secrets[:5]))
    else:
        rep.add("Rahasia", "PASS", "tidak ada pola API key/token/password")
    if missing_paths:
        rep.add("Rujukan file", "FAIL" if studio_root else "WARN",
                f"{len(missing_paths)} path tidak ditemukan: " + "; ".join(missing_paths[:6]))
    else:
        rep.add("Rujukan file", "PASS", "semua path yang disebut ada")


def run_kit(kit: Path, profile_arg: str | None) -> Report:
    rep = Report()
    kit = kit.resolve()
    if not kit.is_dir():
        rep.add("Folder kit", "FAIL", f"{kit} tidak ada")
        return rep
    if any(p.name == "0_Source" for p in [kit] + list(kit.parents)):
        rep.add("Lokasi", "FAIL", "kit berada di dalam 0_Source/ (hanya baca). Pindahkan ke 1_Brand/")
    else:
        rep.add("Lokasi", "PASS", str(kit.parent.name + "/" + kit.name))
    if not re.search(r"_v\d+\.\d+$", kit.name):
        rep.add("Versi folder", "WARN", "nama folder sebaiknya Brand_Kit_vX.Y (versi baru = folder baru)")
    studio_root = kit.parent.parent if kit.parent.name == "1_Brand" else None

    missing = [r for r in REQUIRED if not (kit / r).is_file()]
    if missing:
        rep.add("File wajib", "FAIL", "belum ada: " + ", ".join(missing))
    else:
        rep.add("File wajib", "PASS", f"{len(REQUIRED)} file ada")

    logos = [p for p in (kit / "assets" / "logo").glob("*") if p.suffix.lower() in LOGO_EXT] \
        if (kit / "assets" / "logo").is_dir() else []
    if logos:
        rep.add("Logo", "PASS", ", ".join(p.name for p in sorted(logos)[:5]))
    else:
        rep.add("Logo", "FAIL", "assets/logo/ kosong. Salin logo asli (versi bernama), atau buat wordmark "
                "sementara bertanda [ASUMSI] kalau belum punya logo")

    profile = find_profile(kit, profile_arg)
    profile_text = None
    if profile and profile.is_file():
        profile_text = profile.read_text(encoding="utf-8", errors="replace")
        rep.add("Brand Profile", "PASS", str(profile.name))
    else:
        rep.add("Brand Profile", "FAIL", "1_Brand/Brand_Profile_vX.Y.md belum ditulis dari kit ini")

    token_hexes = set()
    css = kit / "assets" / "brand-tokens.css"
    if css.is_file():
        token_hexes = check_tokens(rep, css)
    img_md = kit / "02-image-generation" / "image-generation-brandkit.md"
    if img_md.is_file():
        check_style_block(rep, img_md, token_hexes, profile_text)
    copy_md = kit / "04-copywriting" / "copy-voice.md"
    if copy_md.is_file():
        check_claims(rep, copy_md, profile_text)

    files = sorted(p for p in kit.rglob("*") if p.is_file() and p.suffix.lower() in (".md", ".css"))
    if profile and profile.is_file():
        files.append(profile.resolve())
    scan_text_files(rep, files, kit, studio_root)

    readme = kit / "README.md"
    if readme.is_file():
        m = re.search(r"Status\s*:\s*\**\s*([A-Za-z]+)", readme.read_text(encoding="utf-8", errors="replace"))
        rep.add("Status README", "INFO", m.group(1).upper() if m else "tidak tertulis (tulis 'Status: DRAFT')")

    assets = kit / "assets"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if p.is_file() and p.name != ".gitkeep":
                h = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
                rep.assets.append({"file": str(p.relative_to(kit)), "kb": round(p.stat().st_size / 1024, 1), "sha12": h})
    return rep


def verdict(rep: Report):
    if rep.fails:
        return "BELUM LOLOS", f"{len(rep.fails)} FAIL harus diperbaiki dulu"
    if rep.asumsi:
        return "DRAFT", f"tinggal persetujuan pemilik untuk {len(rep.asumsi)} baris [ASUMSI]"
    return "SIAP FINAL", "boleh ubah README ke 'Status: FINAL'"


def markdown(kit: Path, rep: Report) -> str:
    v, why = verdict(rep)
    out = [f"# Brand Kit QC: `{kit}`", "", f"Tanggal: {_dt.date.today().isoformat()} · alat: check_kit.py", "",
           "| Cek | Status | Detail |", "|---|---|---|"]
    for r in rep.rows:
        out.append(f"| {r['item']} | {r['status']} | {r['detail'].replace('|', '/')} |")
    out += ["", f"## Baris [ASUMSI] menunggu persetujuan pemilik ({len(rep.asumsi)})", ""]
    if rep.asumsi:
        for a in rep.asumsi[:40]:
            out.append(f"- `{a['where']}` {a['text']}")
        if len(rep.asumsi) > 40:
            out.append(f"- … {len(rep.asumsi) - 40} lagi")
    else:
        out.append("- tidak ada")
    out.append(f"\nSudah disetujui ([DISETUJUI ...]): {rep.approved}")
    if rep.assets:
        out += ["", "## Aset", "", "| File | KB | sha256 (12) |", "|---|---|---|"]
        for a in rep.assets:
            out.append(f"| `{a['file']}` | {a['kb']} | {a['sha12']} |")
    out += ["", f"**Verdict: {v}** ({why})"]
    return "\n".join(out)


def contrast_mode(values, do_suggest: bool) -> int:
    if len(values) % 2:
        print("Butuh pasangan warna: FG BG [FG BG ...]", file=sys.stderr)
        return 2
    out = ["| Teks (FG) | Latar (BG) | Rasio | Teks biasa (4.5) | Teks besar (3.0) | Saran FG |",
           "|---|---|---|---|---|---|"]
    worst = 99.0
    for fg_s, bg_s in zip(values[0::2], values[1::2]):
        # terima juga hex tanpa '#', mis. C9A84C
        fix = lambda v: '#' + v if re.fullmatch(r'[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}', v) else v
        fg, bg = parse_hex(fix(fg_s)), parse_hex(fix(bg_s))
        if fg is None or bg is None:
            print(f"Bukan warna HEX/rgb(): {fg_s} / {bg_s}", file=sys.stderr)
            return 2
        r = contrast(fg, bg)
        worst = min(worst, r)
        sug = hexs(suggest(fg, bg)) if (do_suggest and r < 4.5) else "-"
        out.append(f"| `{hexs(fg)}` | `{hexs(bg)}` | {r:.2f}:1 | {'LOLOS' if r >= 4.5 else 'GAGAL'} | "
                   f"{'LOLOS' if r >= 3 else 'GAGAL'} | {sug} |")
    print("\n".join(out))
    return 0 if worst >= 4.5 else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="QC gate for a brand kit folder, or a quick WCAG contrast check.")
    ap.add_argument("kit", nargs="?", help="path to 1_Brand/Brand_Kit_vX.Y")
    ap.add_argument("--profile", help="Brand Profile path (default: matching version in the kit's parent folder)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--contrast", nargs="+", metavar="HEX", help="pairs FG BG [FG BG ...] to check")
    ap.add_argument("--suggest", action="store_true", help="with --contrast: propose a passing FG colour")
    args = ap.parse_args(argv)

    if args.contrast:
        return contrast_mode(args.contrast, args.suggest)
    if not args.kit:
        ap.error("beri path kit, atau pakai --contrast FG BG")
    kit = Path(args.kit)
    rep = run_kit(kit, args.profile)
    v, why = verdict(rep)
    if args.json:
        print(json.dumps({"kit": str(kit), "verdict": v, "reason": why, "checks": rep.rows,
                          "asumsi": rep.asumsi, "approved": rep.approved, "assets": rep.assets},
                         indent=2, ensure_ascii=False))
    else:
        print(markdown(kit, rep))
    return 0 if v == "SIAP FINAL" else 1


if __name__ == "__main__":
    sys.exit(main())
