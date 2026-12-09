#!/usr/bin/env python3
"""ElevenLabs audio for the video studio: voice-over (with word timings), sound effects, music, transcript.

Usage:
  python3 elevenlabs_audio.py quota
  python3 elevenlabs_audio.py voices [--search kirana]
  python3 elevenlabs_audio.py tts   --voice VOICE_ID --text "..." --out 3_Assets/2_Audio/VO_v1.0.mp3 [--words VO_words_v1.0.json]
  python3 elevenlabs_audio.py sfx   --text "soft whoosh" --seconds 1.5 --out 3_Assets/2_Audio/SFX_Whoosh_v1.0.mp3
  python3 elevenlabs_audio.py music --prompt "gentle warm acoustic, no vocals" --seconds 15 --out 3_Assets/2_Audio/Music_v1.0.mp3
  python3 elevenlabs_audio.py stt   --file 0_Source/talk.mp4 --out 2_Script/Words_v1.0.json [--language ind]

API key: ELEVENLABS_API_KEY (or ELEVENLABS_APIKEY) from the environment, otherwise from the nearest
.env file found walking up from the current folder (or --env-file). The key is never printed.
Every call except quota/voices uses the user's ElevenLabs credits: run only what the user asked for.
Files are never overwritten: pick a new version name instead. Standard library only.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API = "https://api.elevenlabs.io"
KEY_NAMES = ("ELEVENLABS_API_KEY", "ELEVENLABS_APIKEY", "XI_API_KEY")


def find_key(env_file: str | None) -> str:
    for k in KEY_NAMES:
        if os.environ.get(k):
            return os.environ[k].strip()
    candidates = [Path(env_file)] if env_file else [d / ".env" for d in [Path.cwd(), *Path.cwd().parents]]
    for p in candidates:
        if p.is_file():
            for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if "=" not in line or line.startswith("#"):
                    continue
                name, val = line.split("=", 1)
                if name.strip() in KEY_NAMES and val.strip():
                    return val.strip().strip('"').strip("'")
    raise SystemExit("API key ElevenLabs tidak ditemukan. Set ELEVENLABS_API_KEY (environment atau file .env). "
                     "Jangan tempel key di chat.")


def request(key: str, method: str, path: str, *, body=None, headers=None, raw: bytes | None = None, timeout=300):
    h = {"xi-api-key": key, "User-Agent": "content-studio-skill/1.0"}
    data = raw
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(API + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:400]
        raise SystemExit(f"ElevenLabs menolak ({e.code}): {detail}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Gagal terhubung ke ElevenLabs: {e.reason}")


def safe_out(path: str) -> Path:
    p = Path(path)
    if p.exists():
        raise SystemExit(f"{p} sudah ada. Pakai nama versi baru (mis. _v1.1), file lama tidak ditimpa.")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def chars_to_words(alignment: dict) -> list[dict]:
    chars = alignment.get("characters", [])
    starts = alignment.get("character_start_times_seconds", [])
    ends = alignment.get("character_end_times_seconds", [])
    words, cur, s, e = [], "", None, None
    for ch, st, en in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"text": cur, "start": round(s, 3), "end": round(e, 3)})
            cur, s, e = "", None, None
            continue
        if not cur:
            s = st
        cur += ch
        e = en
    if cur:
        words.append({"text": cur, "start": round(s, 3), "end": round(e, 3)})
    return words


def cmd_quota(key, a):
    data, _ = request(key, "GET", "/v1/user/subscription")
    d = json.loads(data)
    used, limit = d.get("character_count"), d.get("character_limit")
    print(f"Paket: {d.get('tier')} · terpakai {used} / {limit} karakter-credit · reset: {d.get('next_character_count_reset_unix')}")


def cmd_voices(key, a):
    data, _ = request(key, "GET", "/v1/voices")
    voices = json.loads(data).get("voices", [])
    q = (a.search or "").lower()
    print("| Nama | voice_id | Label |\n|---|---|---|")
    for v in voices:
        labels = ", ".join(f"{k}:{val}" for k, val in (v.get("labels") or {}).items())
        if q and q not in (v.get("name", "") + labels).lower():
            continue
        print(f"| {v.get('name')} | {v.get('voice_id')} | {labels} |")


def cmd_tts(key, a):
    out = safe_out(a.out)
    words_out = safe_out(a.words) if a.words else None
    body = {"text": a.text, "model_id": a.model,
            "voice_settings": {"stability": a.stability, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True}}
    data, _ = request(key, "POST", f"/v1/text-to-speech/{a.voice}/with-timestamps?output_format=mp3_44100_128", body=body)
    d = json.loads(data)
    out.write_bytes(base64.b64decode(d["audio_base64"]))
    words = chars_to_words(d.get("alignment") or d.get("normalized_alignment") or {})
    if words_out:
        words_out.write_text(json.dumps(words, indent=1, ensure_ascii=False), encoding="utf-8")
    dur = words[-1]["end"] if words else 0
    print(f"VO: {out} ({out.stat().st_size // 1024} KB, ±{dur:.2f} s, {len(words)} kata)" + (f" · timing: {words_out}" if words_out else ""))


def cmd_sfx(key, a):
    out = safe_out(a.out)
    body = {"text": a.text, "duration_seconds": a.seconds, "prompt_influence": a.influence}
    data, _ = request(key, "POST", "/v1/sound-generation?output_format=mp3_44100_128", body=body)
    out.write_bytes(data)
    print(f"SFX: {out} ({len(data) // 1024} KB)")


def cmd_music(key, a):
    out = safe_out(a.out)
    body = {"prompt": a.prompt, "music_length_ms": int(a.seconds * 1000)}
    data, _ = request(key, "POST", "/v1/music?output_format=mp3_44100_128", body=body, timeout=600)
    out.write_bytes(data)
    print(f"Musik: {out} ({len(data) // 1024} KB)")


def cmd_stt(key, a):
    out = safe_out(a.out)
    src = Path(a.file)
    if not src.is_file():
        raise SystemExit(f"File tidak ada: {src}")
    boundary = uuid.uuid4().hex
    fields = {"model_id": a.model, "timestamps_granularity": "word"}
    if a.language:
        fields["language_code"] = a.language
    parts = []
    for k, v in fields.items():
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{src.name}\"\r\n"
                 f"Content-Type: application/octet-stream\r\n\r\n".encode() + src.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    data, _ = request(key, "POST", "/v1/speech-to-text", raw=b"".join(parts),
                      headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, timeout=600)
    d = json.loads(data)
    words = [{"text": w["text"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)}
             for w in d.get("words", []) if w.get("type", "word") == "word" and w.get("text", "").strip()]
    out.write_text(json.dumps(words, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"Transkrip: {out} ({len(words)} kata, bahasa {d.get('language_code')})")
    print("Teks:", d.get("text", "")[:300])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env-file", help="path .env berisi ELEVENLABS_API_KEY (opsional)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("quota")
    p = sub.add_parser("voices"); p.add_argument("--search")
    p = sub.add_parser("tts"); p.add_argument("--voice", required=True); p.add_argument("--text", required=True)
    p.add_argument("--out", required=True); p.add_argument("--words"); p.add_argument("--model", default="eleven_multilingual_v2")
    p.add_argument("--stability", type=float, default=0.5)
    p = sub.add_parser("sfx"); p.add_argument("--text", required=True); p.add_argument("--seconds", type=float, default=1.5)
    p.add_argument("--influence", type=float, default=0.4); p.add_argument("--out", required=True)
    p = sub.add_parser("music"); p.add_argument("--prompt", required=True); p.add_argument("--seconds", type=float, default=15)
    p.add_argument("--out", required=True)
    p = sub.add_parser("stt"); p.add_argument("--file", required=True); p.add_argument("--out", required=True)
    p.add_argument("--language"); p.add_argument("--model", default="scribe_v1")
    a = ap.parse_args()
    key = find_key(a.env_file)
    {"quota": cmd_quota, "voices": cmd_voices, "tts": cmd_tts, "sfx": cmd_sfx, "music": cmd_music, "stt": cmd_stt}[a.cmd](key, a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
