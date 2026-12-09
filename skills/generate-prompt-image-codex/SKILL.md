---
name: generate-prompt-image-codex
description: "Write optimized high-quality prompts for OpenAI gpt-image-2 from rough user ideas, briefs, product concepts, UGC concepts, ad concepts, style references, or image-edit instructions. Use when Codex needs to transform a user's short description into a polished gpt-image-2 prompt, suggest image settings, or create prompt variants. Rendering defaults to the built-in image_gen tool (no API key); the bundled Image API helper is a FALLBACK, used only when the user explicitly opts in and has an API key."
---

# Generate Prompt Image Codex

> **Rendering: the API helper here is a FALLBACK.** When the user wants the actual image,
> render it with the built-in `image_gen` tool (see the `imagegen` system skill). It works
> with a ChatGPT login and needs no API key. Use `scripts/generate_gpt_image_2.py` only
> when the user explicitly asks for the API route and has their own key.

Use this skill primarily to turn rough user input into a polished prompt for `gpt-image-2`.
Do not generate an image unless the user explicitly asks for an image file. Do not call the API unless the user explicitly asks for a live API request or a script.

## Default Output

Return a ready-to-use prompt, not a long explanation.
If the user gives a clear idea, make reasonable creative choices and produce the prompt directly.
If a missing detail would materially change the image, ask one concise question before writing the final prompt.

Default response shape:

```text
Prompt:
...

Settings:
model: gpt-image-2
quality: high
size: 1024x1024
output_format: png
```

Omit `Settings` when the user only wants copy they can paste into an image tool.
Include settings when the user asks for API-ready output, production specs, or multiple variants.

## Prompt Recipe

Write prompts as production art direction.
Convert vague ideas into specific visual instructions with:

- subject and scene
- composition and camera framing
- style, medium, realism level, or render direction
- lighting, color palette, surface, material, and texture details
- background and environment
- exact text to render, if any
- brand, product, or UGC constraints
- aspect ratio or crop safety
- negative constraints when needed

Keep the prompt direct and visual.
Avoid meta phrases like "make a high quality image" unless they are tied to concrete details.
Prefer "shot on a 50mm lens, softbox reflection on glossy packaging, crisp readable label" over generic quality claims.

## High-Quality Defaults

Assume `quality: "high"` for final prompts.
Use a final-asset level of detail unless the user asks for quick drafts.
For `gpt-image-2`, avoid transparent-background instructions unless the user is asking conceptually; the current API does not support `background: "transparent"` for this model.

Use these common sizes unless the user specifies otherwise:

- square product, avatar, icon, social post: `1024x1024`
- landscape hero, thumbnail, banner concept: `1536x1024`
- portrait UGC, poster, story, vertical ad: `1024x1536`

For custom sizes, keep dimensions divisible by 16 and the aspect ratio between 1:3 and 3:1.
Read `references/api-notes.md` for API constraints when writing API-ready settings.

## Prompt Patterns

For product images, include product position, camera angle, surface, prop density, lighting setup, material handling, label readability, background, and crop safety.

For UGC images, include creator type, environment, natural pose, phone or camera perspective, realistic imperfections, wardrobe, lighting, and authentic platform feel.

For ads or marketing visuals, include offer context, focal hierarchy, whitespace for copy, brand-safe palette, premium finish, and exact text only if the model should render text in the image.

For educational or tutorial visuals, include clean composition, readable objects, real-world context, diagram-like clarity if needed, and no clutter.

For image edits, preserve the important parts of the source image explicitly.
State what changes, what stays unchanged, and how the edit should blend with lighting, perspective, shadows, and materials.

## Variants

When the user asks for options, create distinct prompt variants rather than minor wording changes.
Vary concept, composition, camera angle, environment, or art direction.
Keep each variant ready to paste into `gpt-image-2`.

## Optional Image API Helper (fallback)

Use `scripts/generate_gpt_image_2.py` only when the user explicitly wants the actual API request instead of the built-in `image_gen` tool.
The helper defaults to `model=gpt-image-2`, `quality=high`, `size=1024x1024`, and `output_format=png`.

Environment (do not print the key):

- API key: `OPENAI_API_KEY`, then `CLIPROXY_API_KEY` (alias).
- Base URL: `--api-base`, then `OPENAI_BASE_URL`, then `CLIPROXY_URL` (alias), else `https://api.openai.com/v1`. With or without a trailing `/v1`, e.g. `export OPENAI_BASE_URL="https://your-gateway.example.com"` for an OpenAI-compatible gateway.

Dry-run an API request:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-prompt-image-codex/scripts/generate_gpt_image_2.py" \
  --prompt "Premium studio product photo on a clean white sweep, softbox reflections, crisp readable label typography" \
  --size 1536x1024 \
  --dry-run
```

Generate an image file when the user has opted in and `OPENAI_API_KEY` is available:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/generate-prompt-image-codex/scripts/generate_gpt_image_2.py" \
  --prompt-file prompt.txt \
  --size 1536x1024 \
  --quality high \
  --output hero.png
```
