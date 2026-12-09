# GPT Image 2 API Notes

Sources:

- OpenAI image generation guide: https://developers.openai.com/api/docs/guides/image-generation
- OpenAI Images API reference: https://developers.openai.com/api/reference/resources/images/index.md

## API Choice

Use the Image API when the task is one direct generation or edit and the caller needs to select `gpt-image-2`.
Use the Responses API image generation tool when the task needs multi-turn image state, conversational edits, or file IDs in context.

The Image API endpoints are:

- `POST /v1/images/generations`
- `POST /v1/images/edits`

## Generation Parameters

Core request body:

```json
{
  "model": "gpt-image-2",
  "prompt": "...",
  "quality": "high",
  "size": "1024x1024",
  "output_format": "png"
}
```

GPT image prompt length limit is 32000 characters.
`n` can request multiple images in one call, with valid values from 1 to 10.
GPT Image models return base64 image data by default; do not use `response_format`.

## Quality

Use `quality: "high"` for final assets.
Use `medium` only when the user asks for a faster or cheaper intermediate result.
Use `low` for drafts, thumbnails, or prompt exploration.
`auto` is available, but this skill should prefer explicit `high`.

## Size

`gpt-image-2` accepts arbitrary `WIDTHxHEIGHT` sizes when:

- width and height are divisible by 16
- aspect ratio is between 1:3 and 3:1
- resolution stays within current model pixel and edge limits

Standard safe sizes are `1024x1024`, `1536x1024`, and `1024x1536`.
Resolutions above `2560x1440` are experimental.
The maximum documented resolution is `3840x2160`.
Square images are typically fastest.

## Output Format

Use `png` by default.
Use `jpeg` for faster photo-like outputs where alpha is irrelevant.
Use `webp` for compressed web assets.
`output_compression` applies to `jpeg` and `webp`, from 0 to 100.

## Background

The docs state that `gpt-image-2` does not currently support transparent backgrounds.
Do not send `background: "transparent"` with this model.
Use `opaque`, `auto`, or omit the parameter.

## Edits

Use edits for existing image modification, generating from reference images, or masked edits.
The guide shows `gpt-image-2` edit examples with multipart image inputs.
If multiple images are sent with a mask, the mask applies to the first image.

Mask requirements:

- image and mask must have the same size and format
- both must be under 50 MB
- mask must include an alpha channel

For `gpt-image-2`, omit `input_fidelity`; image inputs are processed at high fidelity automatically.

## Streaming

Both the Image API and Responses API can stream.
`partial_images` can be 0 to 3.
Each partial image adds extra image output tokens.

## Moderation And Failures

The `moderation` parameter supports `auto` and `low` for GPT Image models.
Use `auto` unless the user explicitly needs less restrictive filtering and the request is policy-compliant.

Handle blocked prompts, invalid sizes, unsupported parameters, and mask-shape issues by changing the request.
Retry only transient rate-limit or server failures.
