#!/usr/bin/env python3
"""Dominant colours from logo / product images -> HEX list with share %.

Usage:
    python3 extract_palette.py IMAGE [IMAGE ...] [--colors 6] [--keep-bg]
                               [--min-share 1.0] [--merge 14] [--json OUT.json | --json -]

What it does
  - Ignores transparent pixels. By default also ignores near-white and near-black
    pixels (paper/backdrop/shadow); pass --keep-bg to count them.
  - Merges similar shades (CIE Lab distance, --merge) so anti-aliased logo edges do
    not show up as a dozen extra colours. The HEX shown is the most frequent exact
    colour inside each group, so flat logo fills come out exact.
  - Prints one Markdown table per image: HEX, share %, rough name, lightness,
    contrast vs white and vs black (WCAG 2.x), and a role hint.
  - SVG logos: colours are read from the SVG source (fill/stroke/style). Their
    "share" is share of mentions, not of area.

Pillow is optional. With Pillow: PNG, JPEG, WebP, GIF, BMP, TIFF. Without Pillow:
PNG only (standard-library decoder; slower on big files) plus SVG. For JPEG/WebP
without Pillow the script says how to install Pillow or convert to PNG.

Read-only: it never edits, moves or uploads files. Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAX_SIDE = 200  # pixels per side after downsampling


class NeedPillow(Exception):
    pass


# ---------------------------------------------------------------- colour math
def _lin(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb) -> float:
    r, g, b = (_lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def to_lab(rgb):
    r, g, b = (_lin(v) for v in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def hex_of(rgb) -> str:
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


def rough_name(rgb) -> str:
    """Very rough English colour name, good enough as a starting label for prompts."""
    L, a, b = to_lab(rgb)
    chroma = (a * a + b * b) ** 0.5
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255.0 for v in rgb))
    hue = h * 360
    if L >= 95 and chroma < 6:
        return "white"
    if L <= 12 and chroma < 12:
        return "black"
    if chroma < 8:
        if L > 80:
            return "light gray"
        if L < 35:
            return "charcoal"
        return "gray"
    names = [(8, "red"), (25, "orange-red"), (40, "orange"), (65, "yellow"), (90, "lime"),
             (150, "green"), (185, "teal"), (200, "cyan"), (250, "blue"), (275, "indigo"),
             (300, "purple"), (335, "magenta"), (350, "pink"), (361, "red")]
    base = next(n for limit, n in names if hue < limit)
    if base == "orange-red" and 35 <= L <= 60 and chroma >= 30:
        return "terracotta"
    if base == "orange-red":
        base = "orange" if chroma < 30 else base
    if base in ("orange", "yellow", "red") and chroma < 30:
        if L > 80:
            return "cream" if base != "red" else "blush"
        if L > 60:
            return "beige" if base != "red" else "dusty pink"
        return "brown"
    if base == "orange" and L < 45:
        return "brown" if chroma < 45 else "rust"
    if base in ("blue", "cyan", "teal") and chroma < 25:
        base = "steel blue" if base == "blue" else "slate " + base
    if L < 30:
        prefix = "deep "
    elif L < 45:
        prefix = "dark "
    elif L > 85:
        prefix = "pale "
    elif L > 70:
        prefix = "light "
    else:
        prefix = ""
    if chroma < 20 and not base.startswith(("steel", "slate")):
        prefix = "muted " + prefix
    return (prefix + base).strip()


def role_hint(rgb) -> str:
    L, a, b = to_lab(rgb)
    chroma = (a * a + b * b) ** 0.5
    cw, cb = contrast(rgb, (255, 255, 255)), contrast(rgb, (0, 0, 0))
    if L >= 90 and chroma < 15:
        return "latar / netral terang"
    if cw >= 7 and chroma < 35:
        return "teks / latar gelap"
    if chroma >= 25:
        if cw >= 4.5:
            return "primary (teks putih di atasnya OK)"
        if cb >= 4.5:
            return "aksen (teks gelap di atasnya)"
        return "aksen besar saja (kontras pas-pasan)"
    if cw >= 4.5:
        return "teks sekunder / netral gelap"
    return "netral (foto, panel)"


def is_background(rgb) -> bool:
    L, a, b = to_lab(rgb)
    chroma = (a * a + b * b) ** 0.5
    return (L >= 94 and chroma <= 8) or L <= 8


# ---------------------------------------------------------------- loaders
def load_with_pillow(path: Path, max_side: int):
    from PIL import Image  # type: ignore

    with Image.open(path) as im:
        im.load()
        if getattr(im, "is_animated", False):
            im.seek(0)
        im = im.convert("RGBA")
        w, h = im.size
        scale = max(w, h) / float(max_side)
        if scale > 1:
            # NEAREST keeps real colours (no blended in-between shades)
            im = im.resize((max(1, int(w / scale)), max(1, int(h / scale))), Image.NEAREST)
        data = im.getdata()
        return list(data), (w, h)


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def load_png_stdlib(path: Path, max_side: int):
    data = path.read_bytes()
    if data[:8] != PNG_SIG:
        raise NeedPillow("bukan PNG")
    pos, idat, plte, trns, ihdr = 8, [], None, None, None
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"IDAT":
            idat.append(chunk)
        elif ctype == b"PLTE":
            plte = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IEND":
            break
    if not ihdr:
        raise NeedPillow("PNG rusak (IHDR tidak ada)")
    w, h, depth, ctype, _comp, _filt, interlace = ihdr
    if interlace:
        raise NeedPillow("PNG interlaced")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if channels is None:
        raise NeedPillow(f"tipe warna PNG {ctype} tidak didukung")
    if not (depth in (8, 16) or (ctype == 3 and depth in (1, 2, 4))):
        raise NeedPillow(f"bit depth {depth} tidak didukung tanpa Pillow")
    raw = zlib.decompress(b"".join(idat))
    bits_pp = channels * depth
    stride = (w * bits_pp + 7) // 8
    bpp = max(1, bits_pp // 8)
    step = max(1, int(max(w, h) / max_side))
    rows_wanted = set(range(0, h, step))
    pal = []
    if ctype == 3 and plte:
        alphas = list(trns) if trns else []
        for i in range(len(plte) // 3):
            a = alphas[i] if i < len(alphas) else 255
            pal.append((plte[3 * i], plte[3 * i + 1], plte[3 * i + 2], a))
    trns_key = None
    if trns and ctype in (0, 2):
        vals = struct.unpack(">" + "H" * (len(trns) // 2), trns)
        trns_key = vals
    pixels = []
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        ftype = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                upleft = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, prev[i], upleft)) & 0xFF
        prev = line
        if y not in rows_wanted:
            continue
        for x in range(0, w, step):
            if ctype == 3:
                if depth == 8:
                    idx = line[x]
                else:
                    per = 8 // depth
                    byte = line[x // per]
                    shift = 8 - depth * (x % per + 1)
                    idx = (byte >> shift) & ((1 << depth) - 1)
                pixels.append(pal[idx] if idx < len(pal) else (0, 0, 0, 255))
                continue
            bw = depth // 8
            o = x * channels * bw
            vals = [line[o + k * bw] for k in range(channels)]  # high byte if 16-bit
            if ctype == 0:
                g = vals[0]
                a = 255
                if trns_key is not None and depth == 8 and g == trns_key[0]:
                    a = 0
                pixels.append((g, g, g, a))
            elif ctype == 4:
                pixels.append((vals[0], vals[0], vals[0], vals[1]))
            elif ctype == 2:
                a = 255
                if trns_key is not None and depth == 8 and tuple(vals) == tuple(trns_key):
                    a = 0
                pixels.append((vals[0], vals[1], vals[2], a))
            else:
                pixels.append((vals[0], vals[1], vals[2], vals[3]))
    return pixels, (w, h)


NAMED = {"white": (255, 255, 255), "black": (0, 0, 0)}


def parse_css_color(token: str):
    token = token.strip()
    m = re.fullmatch(r"#([0-9a-fA-F]{3,8})", token)
    if m:
        hx = m.group(1)
        if len(hx) in (3, 4):
            hx = "".join(c * 2 for c in hx)
        if len(hx) not in (6, 8):
            return None
        rgb = tuple(int(hx[i:i + 2], 16) for i in (0, 2, 4))
        a = int(hx[6:8], 16) / 255 if len(hx) == 8 else 1.0
        return rgb, a
    m = re.fullmatch(r"rgba?\(([^)]*)\)", token, re.I)
    if m:
        parts = [x for x in re.split(r"[\s,/]+", m.group(1).strip()) if x]
        try:
            vals = [float(x[:-1]) * 2.55 if x.endswith("%") else float(x) for x in parts[:3]]
            a = 1.0
            if len(parts) > 3:
                a = float(parts[3][:-1]) / 100 if parts[3].endswith("%") else float(parts[3])
            return tuple(max(0, min(255, int(round(v)))) for v in vals), a
        except ValueError:
            return None
    if token.lower() in NAMED:
        return NAMED[token.lower()], 1.0
    return None


def svg_colors(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    found = Counter()
    for m in re.finditer(r"(?:fill|stroke|stop-color|color)\s*[:=]\s*[\"']?\s*(#[0-9a-fA-F]{3,8}|rgba?\([^)]*\)|white|black)",
                         text, re.I):
        parsed = parse_css_color(m.group(1))
        if parsed and parsed[1] >= 0.35:
            found[parsed[0]] += 1
    return found


# ---------------------------------------------------------------- analysis
def summarize(counter: Counter, keep_bg: bool, n: int, min_share: float, merge_de: float):
    counted = Counter()
    bg = 0
    for rgb, c in counter.items():
        if not keep_bg and is_background(rgb):
            bg += c
        else:
            counted[rgb] += c
    total = sum(counted.values())
    clusters = []  # dict(seed, count, lab_sum, labw)
    # Coarse bins first (5 bits/channel) so the greedy merge stays fast on photos.
    bins = {}
    for rgb, c in counted.items():
        key = (rgb[0] >> 3, rgb[1] >> 3, rgb[2] >> 3)
        b = bins.setdefault(key, [0, Counter()])
        b[0] += c
        b[1][rgb] += c
    for key, (count, exacts) in sorted(bins.items(), key=lambda kv: -kv[1][0]):
        seed_rgb = exacts.most_common(1)[0][0]
        lab = to_lab(seed_rgb)
        best, best_d = None, None
        for cl in clusters:
            cl_lab = cl["lab"]
            d = sum((lab[i] - cl_lab[i]) ** 2 for i in range(3)) ** 0.5
            if d <= merge_de and (best_d is None or d < best_d):
                best, best_d = cl, d
        if best is None:
            clusters.append({"lab": lab, "count": count, "exacts": Counter(exacts)})
        else:
            best["count"] += count
            best["exacts"].update(exacts)
    clusters.sort(key=lambda cl: -cl["count"])
    out = []
    other = 0.0
    for cl in clusters:
        share = 100.0 * cl["count"] / total if total else 0.0
        if len(out) >= n or share < min_share:
            other += share
            continue
        rgb = cl["exacts"].most_common(1)[0][0]
        L = to_lab(rgb)[0]
        out.append({
            "hex": hex_of(rgb),
            "share": round(share, 1),
            "name": rough_name(rgb),
            "lightness": round(L),
            "contrast_white": round(contrast(rgb, (255, 255, 255)), 2),
            "contrast_black": round(contrast(rgb, (0, 0, 0)), 2),
            "role_hint": role_hint(rgb),
        })
    grand = total + bg
    return {
        "colors": out,
        "other_share": round(other, 1),
        "background_ignored_pct": round(100.0 * bg / grand, 1) if grand else 0.0,
        "counted": total,
    }


def analyse(path: Path, args) -> dict:
    info = {"file": str(path)}
    if path.suffix.lower() == ".svg":
        counter = svg_colors(path)
        info.update({"engine": "svg-source", "note": "porsi = porsi sebutan warna di kode SVG, bukan luas bidang"})
        if not counter:
            info["error"] = "tidak ada warna eksplisit di SVG (mungkin pakai currentColor/CSS luar)"
            return info
        info.update(summarize(counter, args.keep_bg, args.colors, args.min_share, args.merge))
        return info
    pixels, size = None, None
    use_pillow = not args.no_pillow
    if use_pillow:
        try:
            pixels, size = load_with_pillow(path, MAX_SIDE)
            info["engine"] = "pillow"
        except ImportError:
            use_pillow = False
        except Exception as exc:  # unreadable file
            info["error"] = f"gagal dibaca dengan Pillow: {exc}"
            return info
    if not use_pillow:
        try:
            pixels, size = load_png_stdlib(path, MAX_SIDE)
            info["engine"] = "stdlib-png"
        except NeedPillow as exc:
            info["error"] = (
                f"perlu Pillow ({exc}). Pasang: python3 -m pip install --user Pillow "
                "(Windows: py -m pip install --user Pillow), atau simpan ulang gambarnya sebagai PNG "
                "lalu jalankan lagi.")
            return info
        except (OSError, zlib.error, struct.error, IndexError) as exc:
            info["error"] = f"PNG gagal dibaca: {exc}"
            return info
    info["size"] = f"{size[0]}x{size[1]}"
    counter = Counter()
    transparent = 0
    for r, g, b, a in pixels:
        if a < 128:
            transparent += 1
            continue
        counter[(r, g, b)] += 1
    info["sampled_pixels"] = len(pixels)
    info["transparent_pct"] = round(100.0 * transparent / len(pixels), 1) if pixels else 0.0
    if not counter:
        info["error"] = "semua piksel transparan"
        return info
    info.update(summarize(counter, args.keep_bg, args.colors, args.min_share, args.merge))
    if info["counted"] == 0:
        # e.g. a white or black logo variant: count those pixels instead of reporting nothing
        info.update(summarize(counter, True, args.colors, args.min_share, args.merge))
        info["note"] = "semua piksel putih/hitam (logo versi putih/hitam?): dihitung ulang seperti --keep-bg"
    return info


def markdown(results) -> str:
    lines = []
    for r in results:
        lines.append(f"### Palet: `{r['file']}`")
        if r.get("error"):
            lines.append(f"- GAGAL: {r['error']}")
            lines.append("")
            continue
        meta = [f"engine {r.get('engine')}"]
        if r.get("size"):
            meta.append(f"{r['size']} px")
        if "transparent_pct" in r:
            meta.append(f"transparan {r['transparent_pct']}%")
        meta.append(f"latar putih/hitam diabaikan {r['background_ignored_pct']}%")
        lines.append("- " + " · ".join(meta))
        if r.get("note"):
            lines.append(f"- catatan: {r['note']}")
        lines.append("")
        lines.append("| # | HEX | Porsi | Nama kasar | L* | Kontras vs putih | vs hitam | Saran peran |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for i, c in enumerate(r["colors"], 1):
            lines.append(f"| {i} | `{c['hex']}` | {c['share']}% | {c['name']} | {c['lightness']} | "
                         f"{c['contrast_white']}:1 | {c['contrast_black']}:1 | {c['role_hint']} |")
        if r.get("other_share"):
            lines.append(f"| - | lainnya | {r['other_share']}% | warna kecil/tepi | | | | |")
        lines.append("")
    lines.append("Porsi = persen dari piksel yang dihitung (tanpa transparan dan tanpa latar putih/hitam, "
                 "kecuali --keep-bg). Nama kasar hanya label awal; nama final ditentukan di brand kit.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dominant colours from logo/product images (Markdown + optional JSON).")
    ap.add_argument("images", nargs="+", help="image files (png, jpg, webp, svg, ...)")
    ap.add_argument("--colors", type=int, default=6, help="max colours per image (default 6)")
    ap.add_argument("--keep-bg", action="store_true", help="count near-white / near-black pixels too")
    ap.add_argument("--min-share", type=float, default=1.0, help="hide colours below this %% (default 1.0)")
    ap.add_argument("--merge", type=float, default=14.0, help="merge shades closer than this Lab distance (default 14)")
    ap.add_argument("--json", metavar="OUT", help="also write JSON to OUT ('-' = print JSON only)")
    ap.add_argument("--no-pillow", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    results = []
    for name in args.images:
        path = Path(name)
        if not path.is_file():
            results.append({"file": name, "error": "file tidak ditemukan"})
            continue
        results.append(analyse(path, args))

    if args.json == "-":
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(markdown(results))
        if args.json:
            Path(args.json).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"\nJSON: {args.json}")
    return 1 if all(r.get("error") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
