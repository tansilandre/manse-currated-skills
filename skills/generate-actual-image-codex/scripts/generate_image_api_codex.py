#!/usr/bin/env python3
"""Generate images through a CLIPROXY/API-Codex OpenAI-compatible Images API."""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import uuid
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_MODEL = "gpt-image-2"
DEFAULT_SIZE = "1024x1024"
DEFAULT_OUTPUT = "output.png"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a local image file through CLIPROXY/API-Codex.",
    )
    prompt = parser.add_mutually_exclusive_group(required=True)
    prompt.add_argument("--prompt", help="Prompt text to submit.")
    prompt.add_argument("--prompt-file", help="Read prompt text from a file.")
    parser.add_argument("--reference-image", action="append", default=[], help="Optional input/reference image. Repeatable.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help='Output image path. Use "{index}" when --n > 1.')
    parser.add_argument("--response-json", help="Optional path to save the raw API JSON response.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Image model. Defaults to {DEFAULT_MODEL}.")
    parser.add_argument("--size", default=DEFAULT_SIZE, help=f"Image size. Defaults to {DEFAULT_SIZE}.")
    parser.add_argument("--n", type=int, default=1, help="Number of images to request.")
    parser.add_argument("--timeout", type=int, default=900, help="Request timeout in seconds.")
    parser.add_argument("--api-base", help="Override CLIPROXY_URL for this run.")
    parser.add_argument("--dry-run", action="store_true", help="Print the request shape without calling the API.")
    return parser.parse_args()


def read_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text(encoding="utf-8").strip()
    return args.prompt.strip()


def api_base(args: argparse.Namespace) -> str:
    value = args.api_base or os.getenv("CLIPROXY_URL")
    if not value:
        raise SystemExit("CLIPROXY_URL is not set.")
    return value.rstrip("/")


def api_key() -> str:
    value = os.getenv("CLIPROXY_API_KEY")
    if not value:
        raise SystemExit("CLIPROXY_API_KEY is not set.")
    return value


def validate(args: argparse.Namespace, prompt: str) -> None:
    if not prompt:
        raise SystemExit("Prompt is empty.")
    if args.n < 1:
        raise SystemExit("--n must be at least 1.")
    for image in args.reference_image:
        path = Path(image)
        if not path.exists():
            raise SystemExit(f"Reference image does not exist: {path}")
        if not path.is_file():
            raise SystemExit(f"Reference image is not a file: {path}")


def headers(content_type: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key()}",
        "Content-Type": content_type,
    }


def build_payload(args: argparse.Namespace, prompt: str) -> dict[str, Any]:
    return {
        "model": args.model,
        "prompt": prompt,
        "size": args.size,
        "n": args.n,
    }


def post_json(url: str, payload: dict[str, Any], timeout: int) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = Request(url, data=body, headers=headers("application/json"), method="POST")
    return read_response(request, timeout)


def encode_multipart(fields: dict[str, str], images: list[Path]) -> tuple[bytes, str]:
    boundary = f"----api-codex-image-{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for name, value in fields.items():
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        chunks.append(value.encode("utf-8"))
        chunks.append(b"\r\n")

    for image in images:
        content_type = mimetypes.guess_type(image.name)[0] or "application/octet-stream"
        chunks.append(f"--{boundary}\r\n".encode("utf-8"))
        chunks.append(
            (
                f'Content-Disposition: form-data; name="image[]"; filename="{image.name}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n"
            ).encode("utf-8")
        )
        chunks.append(image.read_bytes())
        chunks.append(b"\r\n")

    chunks.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(chunks), boundary


def post_multipart(url: str, payload: dict[str, Any], image_paths: list[str], timeout: int) -> dict[str, Any]:
    fields = {key: str(value) for key, value in payload.items()}
    body, boundary = encode_multipart(fields, [Path(path) for path in image_paths])
    request = Request(
        url,
        data=body,
        headers=headers(f"multipart/form-data; boundary={boundary}"),
        method="POST",
    )
    return read_response(request, timeout)


def read_response(request: Request, timeout: int) -> dict[str, Any]:
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"API error {exc.code}\n{body}") from exc
    except URLError as exc:
        raise SystemExit(f"Network error: {exc}") from exc


def save_response(response: dict[str, Any], output: str) -> list[Path]:
    data = response.get("data") or []
    if not data:
        raise SystemExit(f"No data array in API response:\n{json.dumps(response, indent=2)[:2000]}")

    saved: list[Path] = []
    for index, item in enumerate(data):
        b64_json = item.get("b64_json")
        if not b64_json:
            raise SystemExit(f"No b64_json found for image {index}:\n{json.dumps(item, indent=2)[:2000]}")

        output_path = Path(output.format(index=index))
        if len(data) > 1 and "{index}" not in output:
            output_path = output_path.with_name(f"{output_path.stem}-{index}{output_path.suffix}")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(b64_json))
        saved.append(output_path)

    return saved


def main() -> int:
    args = parse_args()
    prompt = read_prompt(args)
    validate(args, prompt)
    base = api_base(args)
    payload = build_payload(args, prompt)

    if args.reference_image:
        url = f"{base}/v1/images/edits"
        request_preview: dict[str, Any] = {
            "endpoint": url,
            "multipart_fields": payload,
            "reference_images": args.reference_image,
        }
    else:
        url = f"{base}/v1/images/generations"
        request_preview = {"endpoint": url, "json": payload}

    if args.dry_run:
        print(json.dumps(request_preview, indent=2))
        return 0

    if args.reference_image:
        response = post_multipart(url, payload, args.reference_image, args.timeout)
    else:
        response = post_json(url, payload, args.timeout)

    if args.response_json:
        Path(args.response_json).write_text(json.dumps(response, indent=2), encoding="utf-8")

    for path in save_response(response, args.output):
        print(f"saved {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
