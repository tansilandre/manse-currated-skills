#!/usr/bin/env python3
"""Generate or edit high-quality images with OpenAI gpt-image-2.

Uses only Python stdlib so the helper can run in repos without the OpenAI SDK.

Fallback helper: inside Codex the default image path is the built-in image_gen
tool (no API key). Use this only when the user explicitly opts in and has a key.

Environment (first match wins):
  base URL: --api-base, OPENAI_BASE_URL, CLIPROXY_URL (alias), else https://api.openai.com/v1
  API key:  OPENAI_API_KEY, CLIPROXY_API_KEY (alias)
The base URL may be given with or without a trailing /v1.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_BASE = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-image-2"
DEFAULT_QUALITY = "high"
DEFAULT_SIZE = "1024x1024"
DEFAULT_FORMAT = "png"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate or edit images with gpt-image-2. Defaults to quality=high.",
    )
    prompt_group = parser.add_mutually_exclusive_group(required=True)
    prompt_group.add_argument("--prompt", help="Text prompt for the image request.")
    prompt_group.add_argument("--prompt-file", help="Read prompt text from a file.")
    parser.add_argument("--image", action="append", default=[], help="Reference/input image for edits. Repeatable.")
    parser.add_argument("--mask", help="Mask image for localized edits.")
    parser.add_argument("--output", help='Output file or pattern. Use "{index}" with --n > 1. Defaults to image.<format>.')
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Image model. Defaults to gpt-image-2.")
    parser.add_argument("--quality", default=DEFAULT_QUALITY, choices=["low", "medium", "high", "auto"])
    parser.add_argument("--size", default=DEFAULT_SIZE, help='Image size, for example "1024x1024" or "1536x1024".')
    parser.add_argument("--output-format", default=DEFAULT_FORMAT, choices=["png", "jpeg", "webp"])
    parser.add_argument("--output-compression", type=int, help="Compression for jpeg/webp, 0-100.")
    parser.add_argument("--background", choices=["opaque", "auto"], help="Background behavior. Transparent is not supported for gpt-image-2.")
    parser.add_argument("--moderation", choices=["auto", "low"], help="Moderation level for GPT image models.")
    parser.add_argument("--n", type=int, default=1, help="Number of images to request, 1-10.")
    parser.add_argument("--user", help="Optional end-user identifier.")
    parser.add_argument("--api-base", help=f"Override API base URL (default: OPENAI_BASE_URL, then CLIPROXY_URL, then {API_BASE}).")
    parser.add_argument("--dry-run", action="store_true", help="Validate and print the request without calling the API.")
    return parser.parse_args()


def read_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8").strip()
    return args.prompt.strip()


def validate_args(args: argparse.Namespace, prompt: str) -> None:
    if not prompt:
        raise SystemExit("Prompt is empty.")
    if len(prompt) > 32000:
        raise SystemExit("Prompt exceeds the 32000 character GPT image limit.")
    if not 1 <= args.n <= 10:
        raise SystemExit("--n must be between 1 and 10.")
    if args.output_compression is not None and not 0 <= args.output_compression <= 100:
        raise SystemExit("--output-compression must be between 0 and 100.")
    if args.mask and not args.image:
        raise SystemExit("--mask requires at least one --image.")
    if args.model == DEFAULT_MODEL:
        validate_gpt_image_2_size(args.size)
    for image_path in args.image + ([args.mask] if args.mask else []):
        path = Path(image_path)
        if not path.exists():
            raise SystemExit(f"Input file does not exist: {path}")
        if path.stat().st_size >= 50 * 1024 * 1024:
            raise SystemExit(f"Input file is 50 MB or larger: {path}")


def validate_gpt_image_2_size(size: str) -> None:
    if size == "auto":
        return
    match = re.fullmatch(r"(\d+)x(\d+)", size)
    if not match:
        raise SystemExit('--size must be "auto" or WIDTHxHEIGHT, for example 1536x1024.')
    width, height = int(match.group(1)), int(match.group(2))
    if width % 16 != 0 or height % 16 != 0:
        raise SystemExit("For gpt-image-2, width and height must be divisible by 16.")
    ratio = width / height
    if ratio < 1 / 3 or ratio > 3:
        raise SystemExit("For gpt-image-2, aspect ratio must be between 1:3 and 3:1.")
    if width > 3840 or height > 3840 or width * height > 3840 * 2160:
        raise SystemExit("For gpt-image-2, maximum documented resolution is 3840x2160 or the same pixel budget in another orientation.")


def normalize_base(value: str) -> str:
    """Return the base URL ending in /v1, whether or not the caller included it."""
    value = value.strip().rstrip("/")
    return value if value.endswith("/v1") else f"{value}/v1"


def resolve_api_base(args: argparse.Namespace) -> tuple[str, str]:
    """Return (base URL ending in /v1, where it came from)."""
    candidates = (
        ("--api-base", args.api_base),
        ("OPENAI_BASE_URL", os.getenv("OPENAI_BASE_URL")),
        ("CLIPROXY_URL", os.getenv("CLIPROXY_URL")),
    )
    for source, value in candidates:
        if value and value.strip():
            return normalize_base(value), source
    return API_BASE, "default"


def resolve_api_key(base_source: str) -> str:
    # Keep alias pairs together: a CLIPROXY_URL gateway gets CLIPROXY_API_KEY first.
    if base_source == "CLIPROXY_URL":
        order = ("CLIPROXY_API_KEY", "OPENAI_API_KEY")
    else:
        order = ("OPENAI_API_KEY", "CLIPROXY_API_KEY")
    for name in order:
        value = os.getenv(name)
        if value:
            return value
    raise SystemExit("No API key set. Set OPENAI_API_KEY (CLIPROXY_API_KEY is accepted as an alias).")


def auth_headers(api_key: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    headers = {"Authorization": f"Bearer {api_key}"}
    if extra:
        headers.update(extra)
    return headers


def build_generation_payload(args: argparse.Namespace, prompt: str) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "model": args.model,
        "prompt": prompt,
        "quality": args.quality,
        "size": args.size,
        "output_format": args.output_format,
        "n": args.n,
    }
    optional_fields = {
        "output_compression": args.output_compression,
        "background": args.background,
        "moderation": args.moderation,
        "user": args.user,
    }
    payload.update({key: value for key, value in optional_fields.items() if value is not None})
    return payload


def build_edit_fields(args: argparse.Namespace, prompt: str) -> list[tuple[str, str]]:
    fields = [
        ("model", args.model),
        ("prompt", prompt),
        ("quality", args.quality),
        ("size", args.size),
        ("output_format", args.output_format),
        ("n", str(args.n)),
    ]
    optional_fields = {
        "output_compression": args.output_compression,
        "background": args.background,
        "moderation": args.moderation,
        "user": args.user,
    }
    fields.extend((key, str(value)) for key, value in optional_fields.items() if value is not None)
    return fields


def encode_multipart(fields: list[tuple[str, str]], files: list[tuple[str, Path]]) -> tuple[bytes, str]:
    boundary = f"----gpt-image-2-{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields:
        chunks.append(f"--{boundary}\r\n".encode())
        chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode())
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")

    for name, path in files:
        filename = path.name
        content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        chunks.append(f"--{boundary}\r\n".encode())
        chunks.append(
            (
                f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode()
        )
        chunks.append(path.read_bytes())
        chunks.append(b"\r\n")

    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks), boundary


def post_json(url: str, payload: dict[str, Any], api_key: str) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = Request(url, data=body, headers=auth_headers(api_key, {"Content-Type": "application/json"}), method="POST")
    return read_json_response(req)


def post_multipart(url: str, fields: list[tuple[str, str]], files: list[tuple[str, Path]], api_key: str) -> dict[str, Any]:
    body, boundary = encode_multipart(fields, files)
    req = Request(
        url,
        data=body,
        headers=auth_headers(api_key, {"Content-Type": f"multipart/form-data; boundary={boundary}"}),
        method="POST",
    )
    return read_json_response(req)


def read_json_response(req: Request) -> dict[str, Any]:
    try:
        with urlopen(req, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        request_id = exc.headers.get("x-request-id") or exc.headers.get("openai-request-id")
        message = f"Image API error {exc.code}"
        if request_id:
            message += f" request_id={request_id}"
        raise SystemExit(f"{message}\n{error_body}") from exc
    except URLError as exc:
        raise SystemExit(f"Network error: {exc}") from exc


def save_images(response: dict[str, Any], output_pattern: str) -> list[Path]:
    data = response.get("data") or []
    if not data:
        raise SystemExit(f"No image data in response:\n{json.dumps(response, indent=2)}")

    saved: list[Path] = []
    for index, item in enumerate(data):
        b64_json = item.get("b64_json")
        if not b64_json:
            raise SystemExit(f"Image {index} has no b64_json field.")
        output_path = Path(output_pattern.format(index=index))
        if len(data) > 1 and "{index}" not in output_pattern:
            output_path = output_path.with_name(f"{output_path.stem}-{index}{output_path.suffix}")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(b64_json))
        saved.append(output_path)
    return saved


def dry_run(args: argparse.Namespace, prompt: str, api_base: str, base_source: str) -> None:
    if args.image:
        fields = build_edit_fields(args, prompt)
        files = [("image[]", Path(path)) for path in args.image]
        if args.mask:
            files.append(("mask", Path(args.mask)))
        preview = {
            "endpoint": f"{api_base}/images/edits",
            "base_url_source": base_source,
            "fields": fields,
            "files": [(name, str(path)) for name, path in files],
        }
    else:
        preview = {
            "endpoint": f"{api_base}/images/generations",
            "base_url_source": base_source,
            "json": build_generation_payload(args, prompt),
        }
    print(json.dumps(preview, indent=2))


def main() -> int:
    args = parse_args()
    if args.output is None:
        args.output = f"image.{args.output_format}"
    prompt = read_prompt(args)
    validate_args(args, prompt)

    api_base, base_source = resolve_api_base(args)
    if args.dry_run:
        dry_run(args, prompt, api_base, base_source)
        return 0

    api_key = resolve_api_key(base_source)
    if args.image:
        fields = build_edit_fields(args, prompt)
        files = [("image[]", Path(path)) for path in args.image]
        if args.mask:
            files.append(("mask", Path(args.mask)))
        response = post_multipart(f"{api_base}/images/edits", fields, files, api_key)
    else:
        response = post_json(f"{api_base}/images/generations", build_generation_payload(args, prompt), api_key)

    saved = save_images(response, args.output)
    for path in saved:
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
