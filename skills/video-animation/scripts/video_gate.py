#!/usr/bin/env python3
"""Measure a rendered video and write a gate report (Markdown).

Usage:
    python3 video_gate.py VIDEO.mp4 [--out REPORT.md] [--size 1080x1920] [--fps 30]
                          [--duration 15] [--duration-tol 0.5] [--lufs -18] [--lufs-tol 2]
                          [--tp -1.0] [--no-audio-ok] [--json]

Needs ffmpeg + ffprobe on PATH. Standard library only. Read-only on the video.

Measured from the encoded file (not from code):
  - size, fps, duration, frame count, video codec, pix_fmt
  - audio stream, sample rate, channels
  - integrated loudness (LUFS) and true peak (dBTP) via ebur128
  - black segments (blackdetect)
  - motion: mean absolute luma difference between frames sampled at 5 fps (MAD@5fps, 0-255),
    smoothed with a 3-sample median (removes encoder keyframe spikes). Two levels:
      frozen  (< 0.01, typical of a truly frozen frame: 0.0002-0.004)  -> WARN
      subtle  (< 0.35, e.g. slow zoom on a smooth photo)                -> INFO, check by eye
    Stretches >= 1 s and the median of the last second (tail) are reported.
  - sha256 of the file
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import statistics
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

FROZEN_MAD = 0.01     # below this the picture is effectively frozen (compression noise only)
SUBTLE_MAD = 0.35     # below this motion is very subtle; fine for calm shots, check by eye
STILL_MIN_SEC = 1.0   # stretches at least this long are reported
TAIL_SEC = 1.0


def need(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        raise SystemExit(f"{tool} tidak ditemukan di PATH. Pasang ffmpeg dulu (lihat skill studio-setup).")
    return path


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, errors="replace")


def probe(ffprobe: str, video: Path) -> dict:
    p = run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)])
    if p.returncode != 0:
        raise SystemExit(f"ffprobe gagal: {p.stderr.strip()[:300]}")
    return json.loads(p.stdout)


def loudness(ffmpeg: str, video: Path) -> dict:
    p = run([ffmpeg, "-hide_banner", "-nostats", "-i", str(video), "-map", "0:a:0",
             "-af", "ebur128=peak=true", "-f", "null", "-"])
    text = p.stderr
    summary = text[text.rfind("Summary:"):] if "Summary:" in text else ""
    i = re.search(r"I:\s*(-?[\d.]+|-inf)\s*LUFS", summary)
    tp = re.search(r"True peak:\s*Peak:\s*(-?[\d.]+|-inf)\s*dBFS", summary, re.S)
    lra = re.search(r"LRA:\s*(-?[\d.]+)\s*LU", summary)
    f = lambda m: (float("-inf") if m.group(1) == "-inf" else float(m.group(1))) if m else None
    return {"lufs": f(i), "true_peak": f(tp), "lra": f(lra)}


def visual(ffmpeg: str, video: Path) -> dict:
    vf = ("blackdetect=d=0.10:pix_th=0.10,"
          "fps=5,format=gray,tblend=all_mode=difference,signalstats,"
          "metadata=print:key=lavfi.signalstats.YAVG")
    p = run([ffmpeg, "-hide_banner", "-nostats", "-loglevel", "info", "-i", str(video),
             "-map", "0:v:0", "-vf", vf, "-an", "-f", "null", "-"])
    text = p.stderr
    blacks = [(float(a), float(b)) for a, b in
              re.findall(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)", text)]
    times = [float(x) for x in re.findall(r"pts_time:\s*([\d.]+)", text)]
    mads = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([\d.]+)", text)]
    n = min(len(times), len(mads))
    return {"black": blacks, "mad": list(zip(times[:n], mads[:n])),
            "error": p.stderr.strip()[-300:] if p.returncode != 0 else ""}


def smooth(mad: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """3-sample median: removes single-sample spikes (encoder keyframes) without hiding real motion."""
    if len(mad) < 3:
        return list(mad)
    vals = [m for _, m in mad]
    out = [mad[0]]
    for i in range(1, len(mad) - 1):
        out.append((mad[i][0], statistics.median(vals[i - 1:i + 2])))
    out.append(mad[-1])
    return out


def stretches_below(mad: list[tuple[float, float]], limit: float) -> list[tuple[float, float]]:
    out, start = [], None
    step = 0.2
    for t, v in smooth(mad):
        if v < limit:
            start = t if start is None else start
        else:
            if start is not None and t - start >= STILL_MIN_SEC:
                out.append((start, t))
            start = None
    if start is not None and mad and mad[-1][0] + step - start >= STILL_MIN_SEC:
        out.append((start, mad[-1][0] + step))
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_ranges(rs, limit=4) -> str:
    if not rs:
        return "tidak ada"
    parts = []
    for s, e in rs[:limit]:
        parts.append(f"{s:.2f}–{e:.2f}s" if e is not None else f"{s:.2f}s–akhir")
    return ", ".join(parts) + (f" (+{len(rs) - limit})" if len(rs) > limit else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", help="tulis laporan Markdown ke file ini (tidak menimpa file yang sudah ada)")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--duration", type=float, default=None, help="durasi target (detik)")
    ap.add_argument("--duration-tol", type=float, default=0.5)
    ap.add_argument("--lufs", type=float, default=-18.0)
    ap.add_argument("--lufs-tol", type=float, default=2.0)
    ap.add_argument("--tp", type=float, default=-1.0, help="true peak maksimum (dBTP)")
    ap.add_argument("--no-audio-ok", action="store_true", help="video tanpa audio dianggap benar")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    video = Path(args.video)
    if not video.is_file():
        raise SystemExit(f"file tidak ada: {video}")
    ffmpeg, ffprobe = need("ffmpeg"), need("ffprobe")

    meta = probe(ffprobe, video)
    vstreams = [s for s in meta.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in meta.get("streams", []) if s.get("codec_type") == "audio"]
    if not vstreams:
        raise SystemExit("tidak ada stream video")
    v = vstreams[0]
    width, height = int(v.get("width", 0)), int(v.get("height", 0))
    fps = float(Fraction(v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1")) if (
        v.get("avg_frame_rate", "0/0") != "0/0") else 0.0
    duration = float(meta.get("format", {}).get("duration") or v.get("duration") or 0)
    frames = int(v["nb_frames"]) if str(v.get("nb_frames", "")).isdigit() else round(duration * fps)

    loud = loudness(ffmpeg, video) if astreams else {"lufs": None, "true_peak": None, "lra": None}
    vis = visual(ffmpeg, video)
    mad_vals = [m for _, m in vis["mad"]]
    frozen = stretches_below(vis["mad"], FROZEN_MAD)
    subtle = [r for r in stretches_below(vis["mad"], SUBTLE_MAD)]
    tail = [m for t, m in smooth(vis["mad"]) if t >= duration - TAIL_SEC]
    tail_mad = statistics.median(tail) if tail else None
    digest = sha256(video)

    checks = []

    def add(name, ok, value, target, warn=False, info=False):
        status = "PASS" if ok else ("INFO" if info else ("WARN" if warn else "FAIL"))
        checks.append({"check": name, "status": status, "value": value, "target": target})

    ew, eh = (int(x) for x in args.size.lower().split("x"))
    add("Ukuran", (width, height) == (ew, eh), f"{width}x{height}", args.size)
    add("FPS", abs(fps - args.fps) < 0.01, f"{fps:.3f}", f"{args.fps:g}")
    if args.duration is not None:
        add("Durasi", abs(duration - args.duration) <= args.duration_tol, f"{duration:.2f} s",
            f"{args.duration:g} ± {args.duration_tol:g} s")
    else:
        add("Durasi", duration > 0, f"{duration:.2f} s ({frames} frame)", "info", warn=True)
    add("Codec video", v.get("codec_name") == "h264", v.get("codec_name", "?"), "h264")
    add("Pixel format", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt", "?"), "yuv420p (aman di semua platform)")
    if astreams:
        a = astreams[0]
        add("Audio", a.get("codec_name") == "aac" and str(a.get("sample_rate")) == "48000",
            f"{a.get('codec_name')} {a.get('sample_rate')} Hz {a.get('channels')}ch", "aac 48000 Hz", warn=True)
        lufs, tp = loud["lufs"], loud["true_peak"]
        if lufs is None or lufs == float("-inf"):
            add("Loudness", False, "tidak terukur / senyap", f"{args.lufs:g} ± {args.lufs_tol:g} LUFS")
        else:
            add("Loudness", abs(lufs - args.lufs) <= args.lufs_tol, f"{lufs:.1f} LUFS",
                f"{args.lufs:g} ± {args.lufs_tol:g} LUFS")
        if tp is not None and tp != float("-inf"):
            add("True peak", tp <= args.tp, f"{tp:.1f} dBTP", f"≤ {args.tp:g} dBTP")
    else:
        add("Audio", args.no_audio_ok, "tidak ada audio", "ada audio (atau --no-audio-ok)", warn=not args.no_audio_ok)
    add("Frame hitam", not vis["black"], fmt_ranges(vis["black"]), "tidak ada")
    if mad_vals:
        add("Gerak MAD@5fps (rata-rata)", statistics.mean(mad_vals) >= SUBTLE_MAD,
            f"{statistics.mean(mad_vals):.2f} (min {min(mad_vals):.3f})", f"≥ {SUBTLE_MAD} (skala luma 0–255)", warn=True)
        add(f"Bagian beku ≥ {STILL_MIN_SEC:g} s", not frozen, fmt_ranges(frozen), f"tidak ada (MAD < {FROZEN_MAD})",
            warn=True)
        add(f"Gerak sangat halus ≥ {STILL_MIN_SEC:g} s", not subtle, fmt_ranges(subtle),
            f"cek mata (MAD < {SUBTLE_MAD})", info=True)
        tail_txt = f"{tail_mad:.3f}" if tail_mad is not None else "-"
        add("Ekor beku (median 1 s terakhir)", tail_mad is not None and tail_mad >= FROZEN_MAD, tail_txt,
            f"≥ {FROZEN_MAD}", warn=True)
    else:
        add("Gerak MAD@5fps", False, "tidak terukur", "-", warn=True)

    fails = sum(c["status"] == "FAIL" for c in checks)
    warns = sum(c["status"] == "WARN" for c in checks)
    verdict = "LOLOS" if fails == 0 and warns == 0 else ("LOLOS DENGAN CATATAN" if fails == 0 else "GAGAL")

    result = {
        "file": str(video), "sha256": digest, "bytes": video.stat().st_size,
        "width": width, "height": height, "fps": fps, "duration": duration, "frames": frames,
        "loudness": loud, "black": vis["black"], "frozen_stretches": frozen, "subtle_stretches": subtle,
        "mad_mean": statistics.mean(mad_vals) if mad_vals else None, "tail_mad": tail_mad,
        "checks": checks, "verdict": verdict,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if fails else 0

    lines = [
        f"# Gate Report — {video.name}",
        "",
        f"- File: `{video}`",
        f"- sha256: `{digest}`",
        f"- Ukuran file: {video.stat().st_size / 1e6:.2f} MB · {width}x{height} · {fps:.3f} fps · "
        f"{duration:.2f} s · {frames} frame",
        "",
        "| Cek | Status | Nilai | Target |",
        "|---|---|---|---|",
    ]
    for c in checks:
        lines.append(f"| {c['check']} | {c['status']} | {c['value']} | {c['target']} |")
    lines += [
        "",
        f"**Verdict otomatis: {verdict}** ({fails} FAIL, {warns} WARN; INFO tidak mengubah verdict)",
        "",
        "Cek manual yang tetap wajib (skill video-qc-checklist): ejaan & klaim di teks layar, teks dalam safe zone, "
        "produk tidak terpotong, sinkron suara, lisensi musik.",
    ]
    report = "\n".join(lines)
    print(report)
    if args.out:
        out = Path(args.out)
        if out.exists():
            print(f"\n(tidak menulis: {out} sudah ada — pakai nama versi baru)", file=sys.stderr)
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(report + "\n", encoding="utf-8")
            print(f"\nLaporan ditulis ke {out}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
