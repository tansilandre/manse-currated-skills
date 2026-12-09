---
name: generate-actual-image-codex
description: "FALLBACK image path: generate image files through the OpenAI Images API or an OpenAI-compatible gateway using a known prompt and optional reference image. The default image path in Codex is the built-in image_gen tool, which needs no API key. Use this skill only when the user explicitly opts in to the API route and has a key (OPENAI_API_KEY, optional OPENAI_BASE_URL; CLIPROXY_API_KEY and CLIPROXY_URL are accepted aliases): submit a gpt-image-2 generation or edit request, decode b64_json, and save the output image to a local folder."
---

# Generate Actual Image Codex

> **This is a FALLBACK.** In Codex, the default way to make or edit an image is the
> built-in `image_gen` tool (see the `imagegen` system skill). It works with a ChatGPT
> login and needs no API key. Use this skill only when the user explicitly asks for the
> API/gateway route and has their own key. Do not switch to it on your own for size,
> quality or file-path control.

Use this skill when the user already has the prompt or gives a short prompt to run directly through the API.
The goal is to make the image, save it locally, and report the saved path.

## Environment

The helper reads these environment variables:

```bash
export OPENAI_API_KEY="YOUR_API_KEY_HERE"
# Optional: an OpenAI-compatible gateway instead of api.openai.com
export OPENAI_BASE_URL="https://your-gateway.example.com"
```

- Base URL: `--api-base`, then `OPENAI_BASE_URL`, then `CLIPROXY_URL` (alias), else `https://api.openai.com`. With or without a trailing `/v1`.
- API key: `OPENAI_API_KEY`, then `CLIPROXY_API_KEY` (alias). When the base URL comes from `CLIPROXY_URL`, `CLIPROXY_API_KEY` is tried first so a gateway key stays with its gateway.

Do not print the API key. If no key is set, tell the user which variable to set.

The script lives at `"${CODEX_HOME:-$HOME/.codex}/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py"` once the skill is installed.

## Generate

Use the helper script by default:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py" \
  --prompt "A cinematic product photo of a futuristic coffee cup on a marble table, soft morning light, ultra realistic" \
  --output output.png
```

Defaults:

```text
model: gpt-image-2
size: 1024x1024
n: 1
endpoint: <base URL>/v1/images/generations
```

For a prompt stored in a file:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py" \
  --prompt-file prompt.txt \
  --output output.png
```

For multiple images, use `{index}` in the output path:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py" \
  --prompt-file prompt.txt \
  --n 3 \
  --output "renders/output-{index}.png"
```

## Reference Image

If the user provides a reference image, use `--reference-image`.
The helper sends a multipart request to `<base URL>/v1/images/edits`, which is the OpenAI-compatible pattern for image input.

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py" \
  --prompt "Use this product as the reference, keep its shape and label, place it on a marble table in soft morning light" \
  --reference-image product.png \
  --output output.png
```

If the gateway only supports `/v1/images/generations`, omit `--reference-image` and fold the visual direction into the prompt.

## Raw Curl Fallback

Use curl only if the helper is unavailable or needs debugging (set `OPENAI_BASE_URL` without the trailing `/v1` here):

```bash
curl -sS --max-time 900 "${OPENAI_BASE_URL:-https://api.openai.com}/v1/images/generations" \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-image-2",
    "prompt": "A cinematic product photo of a futuristic coffee cup on a marble table, soft morning light, ultra realistic",
    "size": "1024x1024",
    "n": 1
  }' \
  -o image-response.json
```

Then decode `data[0].b64_json` to the requested local image path.

## Verification

After generation, confirm the output file exists and is non-empty:

```bash
ls -lh output.png
```

If the response has no `b64_json`, inspect the saved response JSON or the printed error body before retrying.
