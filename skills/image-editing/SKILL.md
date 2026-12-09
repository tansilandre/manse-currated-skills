---
name: image-editing
description: "Complete ad images as ONE natural AI-model output: edit the approved scene with the image model so headline, claims, pills, CTA and product labels are rendered by the model itself in a single pass — exact copy in the prompt, brand tokens as guidance, retry-and-pick-best for garble. Pillow is QC-only (zoom, measure, compare); never composite text or label crops onto the deliverable. Use when finishing an approved ad scene with on-image copy, claims, CTA or product labels, or when fixing garbled text in a generated ad."
---

# Image Editing — complete ads in one model output

Revised 2026-12-04 on the user's explicit
correction: the v3.1 Pillow overlay (font-rendered text + packshot label
crops pasted onto the scene) looked **unnatural — visible double layering**.
The deliverable must be the AI image model's own output, complete with all
wording and labels, integrated naturally in one pass.

Supersedes the 2026-12-03 deterministic-overlay version (commit `98c3621`).

Canonical source: https://github.com/tansilandre/manse-currated-skills/tree/main/skills/image-editing

## 1. Hard rules

1. **One model output = the deliverable.** All text (headline, claims, pills,
   CTA, emblem values, tagline) and all product labels are rendered by the
   image model inside the scene. No post-hoc text layer, no pasted label
   crop, no vector pill drawn on top. If it is not in the model output, it
   is not in the ad.
2. **Pillow is QC-only.** Allowed: zoom crops, pixel measurement,
   side-by-side comparisons, sha256 logs. Forbidden: drawing, writing,
   pasting or compositing anything onto a delivered image.
3. **Edit, don't restart, when a scene is already approved.** Use a
   built-in `image_gen` edit with the approved base image + the official
   packshot(s) loaded as inputs, so composition and product identity carry
   over. Full regeneration only when the brief has no approved base (e.g. a
   text-free illustration concept).
4. **Claims only from the brandkit whitelist.** Read the allowed claims,
   tagline and pill copy from the brand's brandkit in `0_Source/`; nothing
   else goes on the image. Competitor claims, discounts, ratings from
   references are forbidden.
   *Example (Dermally baby line brandkit):* `pH 5.5`, `Allantoin & Squalane`,
   `teruji dermatologis`, tagline `healthy skin from day one`, pill
   `For sensitive, delicate skin`.
5. **New version = new file.** Never overwrite the base image or any earlier
   batch (workplace-tidy). Keep every attempt, the prompts, and an honest QC note.
6. **Reference images are style guides only** — never an i2i input except the
   brand's own packshots and the project's own approved base images.

## 2. Inputs to read first

- The brand's brandkit in `0_Source/` (folder names vary per brand; the
  layout below is the Dermally brandkit, shown as an example):
  - `01-general/brand-guidelines.md` — voice, claims, label anatomy.
  - `02-image-generation/image-generation-brandkit.md` §6 — text/overlay rules
    (now executed BY the model, not by Pillow).
  - `assets/brand-tokens.css` — colors, fonts, radii, safe margin: translate
    these into prompt language (hex values, type roles, placement).
  - `assets/packshot-*.jpg` (e.g. `packshot-gentle-wash.jpg`,
    `packshot-lotion.jpg`) — the product-identity inputs for i2i; the label
    the model must reproduce.
- The approved base image + its QC notes (which zones need text, which
  labels garbled in the earlier pass).

## 3. Toolchain (Codex)

- **Render / edit:** the built-in `image_gen` tool, following the `imagegen`
  system skill (works with a ChatGPT login, no API key). Use edit mode with
  the approved base image + packshot(s) as inputs.
- **Local files:** built-in edits only see images that are in the
  conversation. Load every local input (base image, packshots) with
  `view_image` first, then run the edit.
- **Output location:** built-in results land under
  `$CODEX_HOME/generated_images/` by default; copy each attempt into the
  project's version folder (§8) with its attempt suffix.
- **QC measurement:** Pillow (`python3 -c "import PIL"` to check it is
  installed) for zoom crops, pixel measurement, side-by-sides and sha256 —
  never for drawing on the deliverable. If Pillow is missing, zoom with
  `view_image` on crops made by any available tool, or ask the user.
- **API/CLI fallback:** only when the user explicitly asks for it and has
  their own key.

Pitfalls:
- Keep the prompt literal. Do not let any tool or step rewrite or "enhance"
  the prompt; a rewritten prompt can replace the product design.
- One generation at a time; review each before the next attempt.
- Known limit: fine print and even product names can garble; retries can
  drift identity colors (e.g. cap blue → terracotta) or drop motifs. §5
  handles this.

## 4. Prompt recipe — exact copy, model-rendered

Write the prompt so the model renders the FINAL ad, text included:

1. **Scene lock.** Describe the base composition to preserve (bands, props,
   lighting, palette) and state that product shape, cap color and label
   anatomy must match the packshot input exactly.
2. **Exact strings in quotes.** Every wording the ad must show, verbatim,
   with its placement, relative size and color, e.g. (example values from
   the Dermally brandkit; use your brand's tokens):
   - Headline top zone, large bold display type, terracotta `#B34E33`:
     "Lembut dari Hari Pertama".
   - Steel `#7A9BB6` rounded pill, white text: "pH 5.5".
   - CTA bottom, rust `#A33118` button, white text: "COBA SEKARANG".
3. **Few words, big type.** Model text fidelity drops with word count and
   small sizes. Headline ≤ 6 words; pills ≤ 4 words; skip micro-copy the
   model cannot render cleanly — a shorter honest claim beats a garbled
   long one. Label microtext: ask for the packshot label as-is (the i2i
   input carries it); do not re-type ingredients lists into the prompt.
4. **Type roles in words** (model has no font files), taken from the
   brandkit's type roles. Example (Dermally): headline = bold geometric
   display (Wavehaus-like); labels/nav = clean grotesque (Gotham-like);
   body = humanist sans (DM Sans-like). Colors as hex.
5. **Negative list.** No watermark, no extra text beyond the listed strings,
   no competitor brands, no ratings/stars, no "THUMBNAIL" header, no
   marketing overlays copied from packshot artwork.
6. Keep safe margin in the prompt: text stays inside the brandkit's safe
   margin on every edge (example: `80 * W / 1080` px in the Dermally
   brand-tokens.css).

Save each prompt verbatim in `prompts/NN.txt` next to the attempts.

## 5. Garble strategy — retry and pick best, never layer

Per image, budget up to 3 attempts:

1. Attempt 1 with the full exact-copy prompt.
2. Zoom every text region at 100% (Pillow crop → view). Judge: spelling
   exact? identity intact (cap color, logo, label anatomy)? motifs present?
3. If garble: retry with a TIGHTENED prompt — fewer words, larger requested
   type, the garbled string repeated once more in quotes, everything else
   unchanged. If a retry fixes text but drifts identity (e.g. cap color),
   REJECT the retry and keep the identity-correct attempt.
4. Pick the best attempt as final. If fine print still garbles after the
   budget: simplify the copy (drop the micro-line, keep the whitelist
   claim) and regenerate — or deliver the cleanest attempt and record the
   residual limitation honestly in the QC note. **Never "fix" it by
   pasting text or a label crop on top.** That is the failure mode this
   revision exists to prevent.

## 6. Copy rules

- Language and voice from the brandkit (example, Dermally: Bahasa
  Indonesia, hangat–menenangkan–edukatif; bilingual ID–EN only where the
  brandkit shows it, e.g. pill/tagline).
- Every number/claim traceable to the brandkit, and to the right product
  line (example, Dermally baby line: pH 5.5, never 3.8 — that is the
  intimate line). No competitor claims, discounts, ratings, or stats
  invented from references.
- CTA verb-first ("Coba Sekarang", "Lihat Rutinitasnya"). Write the exact
  copy list into the QC note so it can be audited against the brandkit.

## 7. QC gate (mandatory, per finished image)

| Gate | Check | Evidence |
|---|---|---|
| T1 | Every text region crisp and readable at 100% zoom; zero garble in the delivered attempt | zoom crops saved in `qc/` |
| T2 | Spelling exact vs brandkit/packshot: product names, claims, tagline, pill | side-by-side crop of packshot label vs model-rendered label |
| T3 | Palette/type roles/radii per brand-tokens.css; ≤2 saturated accents; safe margin kept | token values listed in QC note |
| T4 | Natural integration: text sits in the scene lighting/perspective, no paste seams, no double layering, no text over busy imagery | full-image review |
| T5 | Base image and earlier batches untouched (sha256 before/after); new-version filenames; all attempts kept | sha256 log |

One FAIL = fix (retry per §5) before delivery. If a limitation survives the
retry budget, record it honestly — never hide it and never layer over it.

## 8. Output convention (workplace-tidy)

- New version folder, e.g. `3_Design/BabySkin_Ads_v3_2/` for a revision of
  v3.1 — never overwrite the base folder.
- Files: `<Brand>_<Campaign>_v3_2_01_<Concept>.png` … plus `prompts/`,
  every attempt (`_a1/_a2/_a3`), `qc/` zoom crops, and
  `YYYY-MM-DD_<Campaign>_v3_2_QC.md` (honest: exact copy rendered, attempts
  and why each was picked/rejected, gate results, residual limitations).
- No overlay scripts in the deliverable folder — there is no overlay step.
- Report the finished image paths to the user; `99_Output` only after the
  user approves.

## 9. Provenance

- 2026-12-03 v1 (commit `98c3621`): deterministic Pillow overlay + packshot
  label restore, born from image-model garble in batches 2–3.
- 2026-12-04 v2: the user reviewed the approved v3.1
  finals and found the text/label layering unnatural ("i can see the
  layering of text and label is not natural. we should use the ai image
  model output. no need to double layering on that. fix it and fix the
  skill."). Rule now: one natural model output; Pillow demoted to QC-only.
- 2026-12-09: toolchain made Codex-generic (built-in `image_gen`); brand
  specifics now read from the brand's brandkit in `0_Source/`.
- Companion skills: `image-generation` (scene generation), `brandkit`
  (brand system), `visual-reference-sourcing` (reference QC),
  `workplace-tidy` (file hygiene).
