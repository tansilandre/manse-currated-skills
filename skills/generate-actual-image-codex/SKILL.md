---
name: generate-actual-image-codex
description: Generate image files through an API-Codex or CLIPROXY OpenAI-compatible Images API using a known prompt and optional reference image. Use when Codex should call CLIPROXY_URL with CLIPROXY_API_KEY, submit a gpt-image-2 image generation or edit request, decode b64_json, and save the output image to a local folder.
---

# Generate Actual Image Codex

Use this skill when the user already has the prompt or gives a short prompt to run directly.
The goal is to make the image, save it locally, and report the saved path.

## Environment

Require these environment variables:

```bash
export CLIPROXY_URL="http://100.115.32.80:8317"
export CLIPROXY_API_KEY="YOUR_API_KEY_HERE"
```

Do not print the API key. If either variable is missing, tell the user which one is missing.

## Generate

Use the helper script by default:

```bash
python3 /Users/manse/.codex/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py \
  --prompt "A cinematic product photo of a futuristic coffee cup on a marble table, soft morning light, ultra realistic" \
  --output output.png
```

Defaults:

```text
model: gpt-image-2
size: 1024x1024
n: 1
endpoint: $CLIPROXY_URL/v1/images/generations
```

For a prompt stored in a file:

```bash
python3 /Users/manse/.codex/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py \
  --prompt-file prompt.txt \
  --output output.png
```

For multiple images, use `{index}` in the output path:

```bash
python3 /Users/manse/.codex/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py \
  --prompt-file prompt.txt \
  --n 3 \
  --output "renders/output-{index}.png"
```

## Reference Image

If the user provides a reference image, use `--reference-image`.
The helper sends a multipart request to `$CLIPROXY_URL/v1/images/edits`, which is the OpenAI-compatible pattern for image input.

```bash
python3 /Users/manse/.codex/skills/generate-actual-image-codex/scripts/generate_image_api_codex.py \
  --prompt "Use this product as the reference, keep its shape and label, place it on a marble table in soft morning light" \
  --reference-image product.png \
  --output output.png
```

If the API-Codex service only supports `/v1/images/generations`, omit `--reference-image` and fold the visual direction into the prompt.

## Raw Curl Fallback

Use curl only if the helper is unavailable or needs debugging:

```bash
curl -sS --max-time 900 "$CLIPROXY_URL/v1/images/generations" \
  -H "Authorization: Bearer $CLIPROXY_API_KEY" \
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
