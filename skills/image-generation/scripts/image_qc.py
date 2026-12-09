#!/usr/bin/env python3
"""Measure generated images: size, aspect, alpha, file size, sha256.

Usage:
    python3 image_qc.py FILE [FILE ...] [--expect 1024x1536 | --expect 2:3] [--log] [--json]

  --expect   expected pixel size (WxH) or aspect ratio (W:H); mismatches are flagged
  --log      print rows ready to paste into 99_Output/Handoff_Log.md
  --json     machine-readable output

Standard library only (PNG, JPEG, WebP headers). If Pillow is installed, it also
reports how much of a PNG/WebP is transparent, to prove a cutout really has alpha.
It never edits or moves files.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import hashlib
import json
import struct
import sys
from math import gcd
from pathlib import Path


def png_info(data: bytes) -> dict:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    w, h = struct.unpack(">II", data[16:24])
    color_type = data[25]
    alpha = color_type in (4, 6)
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        if ctype == b"tRNS":
            alpha = True
        if ctype in (b"IDAT", b"IEND"):
            break
        pos += 12 + length
    return {"format": "PNG", "width": w, "height": h, "alpha": alpha}


def jpeg_info(data: bytes) -> dict:
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[pos + 5:pos + 9])
            return {"format": "JPEG", "width": w, "height": h, "alpha": False}
        pos += 2 + length
    raise ValueError("JPEG size marker not found")


def webp_info(data: bytes) -> dict:
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("not a WebP")
    chunk = data[12:16]
    if chunk == b"VP8X":
        flags = data[20]
        w = 1 + int.from_bytes(data[24:27], "little")
        h = 1 + int.from_bytes(data[27:30], "little")
        return {"format": "WebP", "width": w, "height": h, "alpha": bool(flags & 0x10)}
    if chunk == b"VP8L":
        b = data[21:25]
        w = 1 + (((b[1] & 0x3F) << 8) | b[0])
        h = 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
        return {"format": "WebP", "width": w, "height": h, "alpha": bool(b[3] & 0x10)}
    if chunk == b"VP8 ":
        w, h = struct.unpack("<HH", data[26:30])
        return {"format": "WebP", "width": w & 0x3FFF, "height": h & 0x3FFF, "alpha": False}
    raise ValueError("unknown WebP chunk")


def read_info(path: Path) -> dict:
    data = path.read_bytes()
    for fn in (png_info, jpeg_info, webp_info):
        try:
            info = fn(data)
            break
        except (ValueError, struct.error, IndexError):
            continue
    else:
        raise ValueError("format tidak dikenali (butuh PNG/JPEG/WebP)")
    w, h = info["width"], info["height"]
    g = gcd(w, h) or 1
    info.update({
        "path": str(path),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "aspect": f"{w // g}:{h // g}",
        "orientation": "vertikal" if h > w else ("landscape" if w > h else "persegi"),
    })
    info["transparent_pct"] = transparent_pct(path) if info["alpha"] else 0.0
    return info


def transparent_pct(path: Path):
    try:
        from PIL import Image  # optional
    except ImportError:
        return None
    try:
        with Image.open(path) as im:
            alpha = im.convert("RGBA").getchannel("A")
            hist = alpha.histogram()
            total = sum(hist) or 1
            return round(100.0 * sum(hist[:16]) / total, 1)
    except Exception:  # noqa: BLE001 - measurement is best-effort
        return None


def check_expect(info: dict, expect: str):
    if not expect:
        return None
    e = expect.lower().replace(" ", "")
    if "x" in e:
        w, h = (int(v) for v in e.split("x", 1))
        return info["width"] == w and info["height"] == h
    if ":" in e:
        a, b = (int(v) for v in e.split(":", 1))
        return abs(info["width"] / info["height"] - a / b) < 0.01
    raise SystemExit(f"--expect tidak dikenal: {expect} (pakai 1024x1536 atau 2:3)")


def kind_of(path: Path, info: dict) -> str:
    parts = {p.lower() for p in path.parts}
    if info["alpha"] and (info.get("transparent_pct") or 0) > 1:
        return "cutout transparan"
    if "1_clean_scenes" in parts:
        return "scene bersih"
    if "2_finished_ads" in parts:
        return "iklan jadi"
    return "cutout (alpha)" if info["alpha"] else "gambar"


def rel_to_output(path: Path) -> str:
    parts = path.resolve().parts
    for i, p in enumerate(parts):
        if p == "99_Output":
            return "/".join(parts[i + 1:])
    return path.as_posix()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--expect", default="")
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    paths: list[Path] = []
    for pattern in args.files:
        matches = glob.glob(pattern)
        paths.extend(Path(m) for m in (sorted(matches) if matches else [pattern]))

    results, failed = [], 0
    for p in paths:
        if not p.is_file():
            results.append({"path": str(p), "error": "file tidak ada"})
            failed += 1
            continue
        try:
            info = read_info(p)
        except (OSError, ValueError) as exc:
            results.append({"path": str(p), "error": str(exc)})
            failed += 1
            continue
        info["expect_ok"] = check_expect(info, args.expect)
        if info["expect_ok"] is False:
            failed += 1
        results.append(info)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 1 if failed else 0

    if args.log:
        today = _dt.date.today().isoformat()
        print("| Tanggal | File | Jenis | Ukuran | sha256 (12) | Catatan untuk video |")
        print("|---|---|---|---|---|---|")
        for r in results:
            if "error" in r:
                continue
            print(f"| {today} | {rel_to_output(Path(r['path']))} | {kind_of(Path(r['path']), r)} | "
                  f"{r['width']}x{r['height']} | {r['sha256'][:12]} |  |")
        return 1 if failed else 0

    print("| File | Format | Ukuran | Aspek | Alpha | KB | sha256 (12) | Cek |")
    print("|---|---|---|---|---|---|---|---|")
    for r in results:
        if "error" in r:
            print(f"| {r['path']} | - | - | - | - | - | - | ERROR: {r['error']} |")
            continue
        alpha = "tidak"
        if r["alpha"]:
            pct = r.get("transparent_pct")
            alpha = "ya" + (f" ({pct}% transparan)" if pct is not None else "")
        check = "-" if r["expect_ok"] is None else ("OK" if r["expect_ok"] else f"BEDA (harap {args.expect})")
        print(f"| {r['path']} | {r['format']} | {r['width']}x{r['height']} | {r['aspect']} {r['orientation']} | "
              f"{alpha} | {r['bytes'] / 1024:.0f} | {r['sha256'][:12]} | {check} |")
    ok = len(results) - failed
    print(f"\n{ok}/{len(results)} file lolos cek otomatis. Isi gambar tetap wajib dilihat (produk, teks palsu, tangan, tepi).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
