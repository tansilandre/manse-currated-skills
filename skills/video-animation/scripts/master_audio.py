#!/usr/bin/env python3
"""Master a rendered video's audio to a loudness target (two-pass ffmpeg loudnorm). Video is copied untouched.

Usage:
  python3 master_audio.py IN.mp4 OUT.mp4 [--lufs -18] [--tp -1.5] [--lra 11]

Use it when video_gate.py says Loudness FAIL. OUT must be a new file (new version name);
existing files are never overwritten. Needs ffmpeg on PATH. Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")


def measure(ffmpeg, src, lufs, tp, lra):
    p = run([ffmpeg, "-hide_banner", "-nostats", "-i", str(src), "-map", "0:a:0",
             "-af", f"loudnorm=I={lufs}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        raise SystemExit("Gagal mengukur loudness (video tanpa audio?).\n" + p.stderr[-400:])
    return json.loads(m.group(0))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--lufs", type=float, default=-18.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    ap.add_argument("--lra", type=float, default=11.0)
    a = ap.parse_args()
    ffmpeg = shutil.which("ffmpeg") or sys.exit("ffmpeg tidak ditemukan di PATH.")
    src, out = Path(a.src), Path(a.out)
    if not src.is_file():
        raise SystemExit(f"File tidak ada: {src}")
    if out.exists():
        raise SystemExit(f"{out} sudah ada. Pakai nama versi baru, file lama tidak ditimpa.")
    m = measure(ffmpeg, src, a.lufs, a.tp, a.lra)
    print(f"Sebelum: {m['input_i']} LUFS, true peak {m['input_tp']} dBTP")
    af = (f"loudnorm=I={a.lufs}:TP={a.tp}:LRA={a.lra}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
          f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
          f":linear=true,aresample=48000")
    p = run([ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(src), "-map", "0:v:0", "-map", "0:a:0",
             "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)])
    if p.returncode != 0:
        raise SystemExit("ffmpeg gagal:\n" + p.stderr[-400:])
    after = measure(ffmpeg, out, a.lufs, a.tp, a.lra)
    print(f"Sesudah: {after['input_i']} LUFS, true peak {after['input_tp']} dBTP -> {out}")
    print("Lanjut: jalankan video_gate.py pada file baru ini.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
