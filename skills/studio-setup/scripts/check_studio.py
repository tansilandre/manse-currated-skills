#!/usr/bin/env python3
"""Check a Content Studio for Codex or Claude Code: tools, login, skills, folders, brandkit.

Usage:
    python3 check_studio.py [STUDIO_DIR] [--agent auto|codex|claude] [--json] [--no-login-check]

Read-only: it never installs, edits, or deletes anything. Works with Python 3.8+
on macOS, Linux, and Windows (standard library only).
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

MANIFEST_NAME = ".manse-currated-skills.json"

CORE = ["studio-setup", "workplace-tidy", "prior-artifact-recovery", "brandkit", "copywriting", "brand-kit-builder"]
IMAGE = ["image-generation", "image-editing", "visual-reference-sourcing",
         "generate-prompt-image-codex", "generate-actual-image-codex"]
VIDEO = ["video-animation", "video-studio-ops", "video-script-director", "remotion-video-build",
         "video-qc-checklist", "video-release-publish", "product-ads-reel", "video-word-timings",
         "video-worktree-hygiene", "watch"]

STUDIO_DIRS = [
    "0_Source", "1_Brand",
    "2_Image_Generation/1_Brief", "2_Image_Generation/2_Prompt", "2_Image_Generation/3_Generate",
    "2_Image_Generation/4_Review", "2_Image_Generation/99_Output/1_Clean_Scenes",
    "2_Image_Generation/99_Output/2_Finished_Ads",
    "3_Video_Animation/1_Brief", "3_Video_Animation/2_Script", "3_Video_Animation/3_Assets/1_From_Image",
    "3_Video_Animation/4_Edit", "3_Video_Animation/5_Review", "3_Video_Animation/99_Output",
]
STUDIO_FILES = ["AGENTS.md", "2_Image_Generation/AGENTS.md", "3_Video_Animation/AGENTS.md"]

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".DS_Store"}


def run(cmd: list[str], timeout: int = 20) -> tuple[int, str]:
    exe = shutil.which(cmd[0])
    if not exe:
        return 127, ""
    try:
        proc = subprocess.run([exe] + cmd[1:], capture_output=True, text=True,
                              timeout=timeout, errors="replace")
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except (OSError, subprocess.SubprocessError) as exc:
        return 1, str(exc)


def first_line(text: str) -> str:
    return text.splitlines()[0].strip() if text else ""


def version_tuple(text: str) -> tuple[int, ...]:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text or "")
    if not m:
        return ()
    return tuple(int(x) for x in m.groups() if x is not None)


def check_tools(agent: str = "codex") -> list[dict]:
    specs = [
        # name, command, needed for, minimum version
        ("git", ["git", "--version"], "install/update", None),
        ("python", [Path(sys.executable).name, "--version"], "skrip QC", (3, 8)),
        ("node", ["node", "--version"], "video (Remotion)", (18, 0)),
        ("npm", ["npm", "--version"], "video (Remotion)", None),
        ("ffmpeg", ["ffmpeg", "-version"], "video QC", None),
        ("ffprobe", ["ffprobe", "-version"], "video QC", None),
        ("codex", ["codex", "--version"], "semua", None) if agent == "codex"
        else ("claude", ["claude", "--version"], "semua (atau aplikasi Claude, tab Code)", None),
    ]
    rows = []
    for name, cmd, needed, minimum in specs:
        if name == "python":
            code, out = 0, "Python " + platform.python_version()
        else:
            code, out = run(cmd)
        if code == 127:
            rows.append({"item": name, "status": "MISSING", "detail": "tidak ditemukan di PATH", "for": needed})
            continue
        line = first_line(out)
        status = "OK"
        if minimum and version_tuple(line) and version_tuple(line) < minimum:
            status = "OLD"
            line += "  (butuh >= " + ".".join(map(str, minimum)) + ")"
        rows.append({"item": name, "status": status, "detail": line[:90], "for": needed})
    return rows


def check_login(skip: bool) -> dict:
    if skip:
        return {"item": "codex login", "status": "SKIPPED", "detail": "--no-login-check"}
    code, out = run(["codex", "login", "status"], timeout=30)
    if code == 127:
        return {"item": "codex login", "status": "MISSING", "detail": "codex tidak ditemukan"}
    low = out.lower()
    if "not logged in" in low:
        return {"item": "codex login", "status": "WARN",
                "detail": "CLI belum login. Kalau kamu memakai aplikasi Codex yang sudah login, ini boleh diabaikan: "
                          "pastikan saja tool image_gen muncul di sesi gambar. Kalau tidak, jalankan `codex login`."}
    if "logged in" in low:
        return {"item": "codex login", "status": "OK", "detail": first_line(out)[:90]}
    return {"item": "codex login", "status": "UNKNOWN", "detail": first_line(out)[:90] or f"exit {code}"}


def plugin_skill_dirs(codex_home: Path) -> list[Path]:
    cache = codex_home / "plugins" / "cache"
    found = []
    if cache.is_dir():
        for skills_dir in cache.glob("*/content-studio/*/skills"):
            if skills_dir.is_dir():
                found.append(skills_dir)
    return found


def check_skills(codex_home: Path, agent: str = "codex") -> tuple[list[dict], dict]:
    skills_dir = codex_home / "skills"
    manifest = {}
    mpath = skills_dir / MANIFEST_NAME
    if mpath.is_file():
        try:
            manifest = json.loads(mpath.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            manifest = {}
    search = [skills_dir] + (plugin_skill_dirs(codex_home) if agent == "codex" else [])
    expected = manifest.get("skills") or (CORE + IMAGE + VIDEO)

    def where(name: str):
        for base in search:
            if (base / name / "SKILL.md").is_file():
                return base / name
        return None

    rows = []
    for group, names in (("core", CORE), ("image", IMAGE), ("video", VIDEO)):
        in_manifest = [n for n in names if n in expected]
        if group != "core" and manifest and not in_manifest and all(where(n) is None for n in names):
            rows.append({"item": f"skill {group}", "status": "NOT INSTALLED",
                         "detail": f"bundle {group} tidak dipasang (jalankan installer dengan --only {group})"})
            continue
        wanted = names
        missing = [n for n in wanted if where(n) is None]
        status = "OK" if not missing else ("MISSING" if len(missing) == len(wanted) else "PARTIAL")
        detail = f"{len(wanted) - len(missing)}/{len(wanted)} terpasang"
        if missing:
            detail += " · kurang: " + ", ".join(missing)
        rows.append({"item": f"skill {group}", "status": status, "detail": detail})
    if agent == "codex":
        imagegen = skills_dir / ".system" / "imagegen" / "SKILL.md"
        rows.append({"item": "skill sistem imagegen", "status": "OK" if imagegen.is_file() else "MISSING",
                     "detail": "tool bawaan image_gen" if imagegen.is_file()
                     else "update Codex (`codex update`) lalu buka sesi baru"})
    else:
        rows.append({"item": "generate gambar", "status": "INFO",
                     "detail": "Claude tidak punya generator gambar bawaan: pakai Codex (langganan ChatGPT) "
                               "atau foto sendiri"})
    info = {
        "skills_dir": str(skills_dir),
        "plugin_dirs": [str(p) for p in search[1:]],
        "installed_ref": manifest.get("ref"),
        "installed_commit": manifest.get("commit"),
        "installed_at": manifest.get("installed_at"),
    }
    return rows, info


def check_structure(studio: Path) -> list[dict]:
    missing_dirs = [d for d in STUDIO_DIRS if not (studio / d).is_dir()]
    missing_files = [f for f in STUDIO_FILES if not (studio / f).is_file()]
    rows = [{
        "item": "folder studio",
        "status": "OK" if not missing_dirs else "MISSING",
        "detail": "lengkap" if not missing_dirs else "kurang: " + ", ".join(missing_dirs[:6])
        + (" …" if len(missing_dirs) > 6 else ""),
    }, {
        "item": "AGENTS.md",
        "status": "OK" if not missing_files else "MISSING",
        "detail": "root + gambar + video" if not missing_files else "kurang: " + ", ".join(missing_files),
    }]
    stray = [p.name for p in studio.iterdir()
             if p.is_file() and p.name not in {"AGENTS.md", "README.md", "CLAUDE.md"}
             and not p.name.startswith(".")] if studio.is_dir() else []
    if stray:
        rows.append({"item": "root rapi", "status": "WARN",
                     "detail": "file lepas di root: " + ", ".join(sorted(stray)[:5])})
    return rows


def walk(base: Path, max_depth: int = 5):
    base_depth = len(base.parts)
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        if len(Path(root).parts) - base_depth >= max_depth:
            dirs[:] = []
        for f in files:
            if not f.startswith("."):
                yield Path(root) / f


def check_brand(studio: Path) -> tuple[list[dict], dict]:
    src = studio / "0_Source"
    found = {"guides": [], "packshots": [], "logos": [], "tokens": [], "fonts": [], "images": 0}
    if src.is_dir():
        for p in walk(src):
            name = p.name.lower()
            rel = p.relative_to(studio).as_posix()
            ext = p.suffix.lower()
            if ext in {".md", ".pdf", ".txt"} and (
                    "brand" in name or "guideline" in name or "readme" in name
                    or "copy" in name or "image-generation" in name):
                found["guides"].append(rel)
            if ext in IMAGE_EXT:
                found["images"] += 1
                if "packshot" in name or "product" in name or "produk" in name:
                    found["packshots"].append(rel)
                if "logo" in name:
                    found["logos"].append(rel)
            if ext == ".css" and ("token" in name or "brand" in name):
                found["tokens"].append(rel)
            if ext in {".ttf", ".otf", ".woff", ".woff2"}:
                found["fonts"].append(rel)
    has_kit = bool(found["guides"] or found["packshots"] or found["logos"])
    rows = [{
        "item": "brandkit (0_Source)",
        "status": "OK" if has_kit else "EMPTY",
        "detail": (f"{len(found['guides'])} panduan · {len(found['packshots'])} packshot · "
                   f"{len(found['logos'])} logo · {len(found['fonts'])} font · {found['images']} gambar")
        if has_kit else "kosong: taruh brandkit/packshot/logo di 0_Source/",
    }]
    profiles = sorted((studio / "1_Brand").glob("Brand_Profile_v*.md")) if (studio / "1_Brand").is_dir() else []
    latest = max(profiles, key=lambda p: version_tuple(p.name) or (0,)) if profiles else None
    rows.append({
        "item": "Brand Profile",
        "status": "OK" if latest else "MISSING",
        "detail": latest.relative_to(studio).as_posix() if latest
        else "belum ada: minta Codex/Claude membuat dari brandkit (skill studio-setup)",
    })
    handoff = studio / "2_Image_Generation" / "99_Output"
    n_ready = sum(1 for p in walk(handoff) if p.suffix.lower() in IMAGE_EXT) if handoff.is_dir() else 0
    rows.append({"item": "gambar siap untuk video", "status": "INFO",
                 "detail": f"{n_ready} file di 2_Image_Generation/99_Output/"})
    return rows, found


def audio_row(studio: Path) -> dict:
    """ElevenLabs access: only reports whether a key name is present, never its value."""
    names = ("ELEVENLABS_API_KEY", "ELEVENLABS_APIKEY", "XI_API_KEY")
    if any(os.environ.get(n) for n in names):
        return {"item": "audio ElevenLabs", "status": "OK", "detail": "key ada di environment"}
    env = studio / ".env"
    if env.is_file():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            k, _, v = line.partition("=")
            if k.strip() in names and v.strip():
                return {"item": "audio ElevenLabs", "status": "OK", "detail": "key ada di .env studio (isinya tidak dibaca ke layar)"}
    return {"item": "audio ElevenLabs", "status": "INFO",
            "detail": "opsional: taruh ELEVENLABS_API_KEY di .env studio atau sambungkan MCP ElevenLabs untuk voice-over/musik/SFX"}


def disk_row(studio: Path) -> dict:
    try:
        usage = shutil.disk_usage(studio if studio.exists() else Path.cwd())
        free_gb = usage.free / 1e9
        return {"item": "ruang disk", "status": "OK" if free_gb >= 5 else "WARN",
                "detail": f"{free_gb:.1f} GB kosong" + ("" if free_gb >= 5 else " (render video butuh beberapa GB)")}
    except OSError as exc:
        return {"item": "ruang disk", "status": "UNKNOWN", "detail": str(exc)}


def verdicts(tools, login, skills, structure, brand, agent="codex") -> dict:
    t = {r["item"]: r["status"] for r in tools}
    s = {r["item"]: r["status"] for r in skills}
    st_ok = all(r["status"] == "OK" for r in structure if r["item"] != "root rapi")
    brand_ok = any(r["status"] == "OK" for r in brand if r["item"] in {"brandkit (0_Source)", "Brand Profile"})
    image_ok = (agent == "codex" and login["status"] in {"OK", "WARN", "UNKNOWN", "SKIPPED"}
                and s.get("skill core") == "OK" and s.get("skill image") == "OK"
                and s.get("skill sistem imagegen") == "OK" and st_ok)
    video_ok = (all(t.get(k) == "OK" for k in ("node", "npm", "ffmpeg", "ffprobe"))
                and s.get("skill core") == "OK" and s.get("skill video") == "OK" and st_ok)
    return {"image_session": image_ok, "video_session": video_ok, "brand": brand_ok}


def next_steps(tools, login, skills, structure, brand, v, agent="codex") -> list[str]:
    steps = []
    if any(r["status"] != "OK" for r in structure if r["item"] != "root rapi"):
        steps.append("Bangun struktur studio: jalankan installer dengan opsi studio (lihat README repo).")
    if any(r["status"] in {"MISSING", "PARTIAL"} for r in skills if r["item"] != "skill sistem imagegen"):
        steps.append("Pasang ulang skill: jalankan lagi installer dari README repo.")
    for r in skills:
        if r["item"] == "skill sistem imagegen" and r["status"] != "OK":
            steps.append("Skill bawaan imagegen belum ada: buka Codex sekali (atau `codex update`), lalu buka sesi baru.")
        if r["status"] == "NOT INSTALLED":
            group = r["item"].split()[-1]
            steps.append(f"Mau sesi {group} juga? Jalankan installer dengan --only {group} (Windows: -Only {group}).")
    if login["status"] == "WARN":
        steps.append("Tool image_gen butuh login ChatGPT. Di sesi gambar, pastikan image_gen tersedia; "
                     "kalau tidak, jalankan `codex login` lalu buka sesi baru.")
    missing_tools = [r["item"] for r in tools if r["status"] in {"MISSING", "OLD"} and r["item"] not in {"codex", "claude"}]
    if missing_tools:
        steps.append("Pasang/upgrade alat untuk video: " + ", ".join(missing_tools)
                     + " (minta Codex menunjukkan perintah resmi untuk OS kamu, lalu setujui).")
    if not v["brand"]:
        steps.append("Taruh brandkit (panduan, packshot produk, logo) di 0_Source/, atau minta Codex/Claude membuat Brand Profile awal dari website/Instagram brand.")
    elif not any(r["item"] == "Brand Profile" and r["status"] == "OK" for r in brand):
        steps.append("Minta Codex/Claude membuat 1_Brand/Brand_Profile_v1.0.md dari brandkit (skill studio-setup).")
    app = "Codex" if agent == "codex" else "Claude Code"
    if v["image_session"]:
        steps.append("Buka sesi Codex baru di 2_Image_Generation/ lalu tempel Prompt 2.")
    elif agent == "claude":
        steps.append("Gambar AI: pakai Codex (langganan ChatGPT) di 2_Image_Generation/, atau taruh foto sendiri "
                     "di 2_Image_Generation/99_Output/1_Clean_Scenes/.")
    if v["video_session"]:
        steps.append(f"Buka sesi {app} baru di 3_Video_Animation/ lalu tempel Prompt 3 (boleh bersamaan).")
    return steps


def table(rows: list[dict]) -> str:
    out = ["| Cek | Status | Detail |", "|---|---|---|"]
    for r in rows:
        detail = r["detail"].replace("|", "/")
        if r.get("for"):
            detail += f" · untuk {r['for']}"
        out.append(f"| {r['item']} | {r['status']} | {detail} |")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("studio", nargs="?", default=".", help="folder studio (default: folder sekarang)")
    ap.add_argument("--json", action="store_true", help="keluarkan JSON")
    ap.add_argument("--agent", choices=["auto", "codex", "claude"], default="auto",
                    help="app yang dicek (default auto: yang punya manifest instalasi)")
    ap.add_argument("--codex-home", default=os.environ.get("CODEX_HOME") or str(Path.home() / ".codex"))
    ap.add_argument("--claude-home", default=os.environ.get("CLAUDE_CONFIG_DIR") or str(Path.home() / ".claude"))
    ap.add_argument("--no-login-check", action="store_true", help="lewati `codex login status`")
    args = ap.parse_args()

    studio = Path(args.studio).expanduser().resolve()
    agent = args.agent
    if agent == "auto":
        has = lambda home: (Path(home).expanduser() / "skills" / MANIFEST_NAME).is_file()
        agent = "codex" if has(args.codex_home) or not has(args.claude_home) else "claude"
    codex_home = Path(args.codex_home if agent == "codex" else args.claude_home).expanduser()

    tools = check_tools(agent)
    login = check_login(args.no_login_check) if agent == "codex" else {
        "item": "login", "status": "SKIPPED", "detail": "Claude: login dicek oleh aplikasinya sendiri"}
    skills, skill_info = check_skills(codex_home, agent)
    structure = check_structure(studio)
    brand, brand_found = check_brand(studio)
    disk = disk_row(studio)
    audio = audio_row(studio)
    v = verdicts(tools, login, skills, structure, brand, agent)
    steps = next_steps(tools, login, skills, structure, brand, v, agent)

    if args.json:
        print(json.dumps({
            "studio": str(studio), "agent": agent, "os": f"{platform.system()} {platform.release()}",
            "tools": tools, "login": login, "skills": skills, "skill_info": skill_info,
            "structure": structure, "brand": brand, "brand_files": brand_found, "disk": disk, "audio": audio,
            "verdict": v, "next_steps": steps,
        }, indent=2, ensure_ascii=False))
        return 0

    ok = lambda b: "SIAP" if b else "BELUM SIAP"
    print(f"# Cek Content Studio ({'Codex' if agent == 'codex' else 'Claude Code'})\n\nStudio: `{studio}`  \n"
          f"OS: {platform.system()} {platform.release()} · folder skill: `{codex_home / 'skills'}`")
    if skill_info.get("installed_commit"):
        print(f"Skill terpasang dari commit `{skill_info['installed_commit'][:7]}` "
              f"({skill_info.get('installed_at') or '?'})")
    print("\n## Alat\n" + table(tools + [login, audio, disk]))
    print("\n## Skill\n" + table(skills))
    print("\n## Studio & brand\n" + table(structure + brand))
    print("\n## Ringkasan")
    print(f"- Sesi gambar (2_Image_Generation): **{ok(v['image_session']) if agent == 'codex' else 'PAKAI CODEX'}**")
    print(f"- Sesi video (3_Video_Animation): **{ok(v['video_session'])}**")
    print(f"- Brand: **{'ADA' if v['brand'] else 'BELUM ADA'}**")
    if steps:
        print("\n## Langkah berikutnya")
        for i, s in enumerate(steps, 1):
            print(f"{i}. {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
