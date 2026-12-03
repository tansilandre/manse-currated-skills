---
name: image-editing
description: "Finish generated ad images with deterministic post-production: render headline/claim/CTA text with the real brand fonts, restore garbled product labels from official packshots, draw pills and dashed emblems as vectors, and QC every text region at 100% zoom. Use after image-generation whenever an ad still has empty overlay zones or garbled fine print; never ask the image model to render text."
---

# Image Editing — deterministic ad finishing

Packaged by Monica (Dermally Team) 2026-12-03 from the proven limits of
wan2.7-image-pro in batches 2–3: the model garbles fine print and even product
names, and retries drift identity colors. The fix is not another generate —
it is post-production with real fonts, real label artwork, and vector shapes.

Canonical source: https://github.com/tansilandre/manse-currated-skills/tree/main/skills/image-editing

## 1. Hard rules

1. **Text is never generated.** Headlines, claims, pills, CTA, emblem values,
   logos: rendered with font files / drawn as vectors / composited from brand
   assets. The image model only produces scenes without text.
2. **Labels are restored, not re-imagined.** Garbled label areas are covered
   with crops of the official packshot (`assets/packshot-*.jpg`), aligned to
   the label plane. Product identity stays byte-faithful to the packshot.
3. **Claims only from the brandkit whitelist.** For Dermally baby line:
   `pH 5.5`, `Allantoin & Squalane`, `teruji dermatologis`, tagline
   `healthy skin from day one`, pill `For sensitive, delicate skin`.
   Competitor claims, discounts, ratings from references are forbidden.
4. **New version = new file.** Never overwrite the base image or any earlier
   batch (workplace-tidy). Keep the editing script, a QC note, and zoom crops.
5. Generative edits (`bl image edit`) are allowed ONLY for non-text scene
   fixes, following the `image-generation` skill rules (packshot-only i2i
   input, `--prompt-extend false`, `--watermark false`,
   `env -u DASHSCOPE_API_KEY`, `--size` pixels `W*H`). If a fix can be done
   deterministically, do it deterministically.

## 2. Inputs to read first

- Brandkit root (Dermally: `/Users/manse/Documents/Dermally_Demo/0_Source/dermally-brandkit`):
  - `01-general/brand-guidelines.md` — voice, claims, label anatomy (§ kemasan).
  - `02-image-generation/image-generation-brandkit.md` §6 — overlay rules.
  - `assets/brand-tokens.css` — colors, fonts, radii, safe margin (source of truth; do not hardcode hex).
  - `assets/fonts/` — Wavehaus-128Bold.otf, Gotham_*.otf, DMSans-*.woff2.
  - `assets/packshot-gentle-wash.jpg`, `assets/packshot-lotion.jpg`,
    `assets/logo-main.png`, `assets/logo-main-white.png`, `assets/logo-baby-label.png`.
- The base image + its QC notes (which zones are empty, which labels garble).

## 3. Toolchain (verified on this machine 2026-12-03)

- `python3` + **Pillow 11.3** (`from PIL import Image, ImageDraw, ImageFont, ImageFilter`).
- **fontTools + brotli** present — needed because Pillow cannot read `.woff2`.
- Work in the task's design folder; cache converted fonts there, never edit `0_Source`.

### Font prep (run once per task)

```python
from fontTools.ttLib import TTFont
from pathlib import Path

SRC = Path("/Users/manse/Documents/Dermally_Demo/0_Source/dermally-brandkit/assets/fonts")
CACHE = Path("./fonts-cache"); CACHE.mkdir(exist_ok=True)
for w in ["DMSans-400", "DMSans-500", "DMSans-700"]:
    f = TTFont(SRC / f"{w}.woff2")
    f.flavor = None
    f.save(CACHE / f"{w}.ttf")
# OTF loads directly:
# ImageFont.truetype(str(SRC / "Wavehaus-128Bold.otf"), size)
# ImageFont.truetype(str(SRC / "Gotham_Medium.otf"), size)
```

Type roles (brand-tokens.css): display/headline/product name = **Wavehaus 128 Bold**;
nav/subheading/label = **Gotham**; body = **DM Sans** (≥24px at 1080 width, scale
proportionally for other canvas sizes).

### Brand tokens quick reference (always re-read the CSS for exact values)

| Token | Hex | Use |
|---|---|---|
| terracotta | #B34E33 | headline on light bg, emblem stroke, logo |
| rust | #A33118 | CTA button |
| cream | #FFEBD2 | soft panels |
| steel | #7A9BB6 | baby-line pills, wordmark, bands |
| powder | #B2CDD8 | campaign backdrop |
| capblue | #7AB1CF | baby packaging cap |
| sand / mist | #E2CAB0 / #EADED2 | photo neutrals |

Shapes: pill radius = height/2 (999px), block 20px, card 10px.
Safe margin: 80px at 1080×1350 — scale with canvas width (`margin = 80 * W / 1080`).
Headline: terracotta on light backgrounds, white on terracotta; baby line uses steel pills.

## 4. Overlay recipes (Pillow)

### 4.1 Text block

```python
from PIL import Image, ImageDraw, ImageFont

base = Image.open("base.png").convert("RGBA")
layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
font = ImageFont.truetype(str(SRC / "Wavehaus-128Bold.otf"), 96)
d.text((x, y), "Judul Headline", font=font, fill="#B34E33")
out = Image.alpha_composite(base, layer)
```

Center with `d.textbbox((0, 0), text, font=font)`; wrap long copy word-by-word
measuring with `textlength`. Keep every text box inside the safe margin and
inside the empty zone the base image reserved (check the QC notes).

### 4.2 Pill (steel for baby line)

```python
def pill(d, box, fill, text=None, font=None, text_fill="#FFFFFF"):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=(y1 - y0) / 2, fill=fill)
    if text:
        bb = d.textbbox((0, 0), text, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((x0 + (x1 - x0 - tw) / 2 - bb[0],
                y0 + (y1 - y0 - th) / 2 - bb[1]), text, font=font, fill=text_fill)
```

### 4.3 Dashed emblem circle (terracotta stroke, value inside)

```python
import math

def dashed_circle(d, cx, cy, r, stroke="#B34E33", width=6, dashes=28, gap=0.35):
    step = 360 / dashes
    for i in range(dashes):
        a0 = i * step + step * gap / 2
        a1 = (i + 1) * step - step * gap / 2
        d.arc([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=stroke, width=width)
# then center "pH 5.5" inside with Wavehaus, terracotta.
```

Dashed arc motif (batch 3 image 01 lost it in a retry): same `d.arc` segments
along the intended path — vector, crisp at any zoom.

### 4.4 Label restoration from the official packshot

The garbled area is covered with the real label artwork:

```python
pack = Image.open(".../assets/packshot-lotion.jpg").convert("RGBA")
label = pack.crop((lx0, ly0, lx1, ly1))          # measure on the packshot itself
label = label.resize((tw, th), Image.LANCZOS)    # target area on the base image

# feathered mask so edges blend into the tube shading
mask = Image.new("L", label.size, 0)
ImageDraw.Draw(mask).rounded_rectangle([2, 2, tw - 3, th - 3], radius=6, fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(2))
base.paste(label, (tx, ty), mask)
```

Rules:
- Crop coordinates are measured on the packshot (open it, zoom, note the label
  bounds). The restored label must show the full anatomy: line logo → mascot →
  product name → rule → micro claims → blue pill → dashed pH emblem → tagline.
- If the label plane in the scene is tilted, use a quad (perspective) transform
  instead of a plain resize: `label.transform((tw, th), Image.QUAD, coeffs,
  Image.BICUBIC)` with coefficients solved from the four corner
  correspondences (source rect → destination quad). Verify corners visually.
- Match lighting: if the scene is darker/warmer than the packshot, apply a
  subtle `ImageEnhance.Brightness/Color` on the crop only, never on the text.
- Product name must end up exactly as on the packshot (batch 3 lesson:
  "Daily Molsturizing Lotion" garble in image 05 is fixed this way, not by retry).

### 4.5 Logo

Composite `assets/logo-main.png` (or `-white.png` on dark/terracotta) with its
alpha channel; scale with LANCZOS; never redraw or generate a logo.

## 5. Copy rules

- Bahasa Indonesia, hangat–menenangkan–edukatif (brand voice); bilingual ID–EN
  only where the brandkit shows it (pill/tagline).
- Every number/claim traceable to the brandkit. Baby line: pH 5.5 (never 3.8 —
  that is the intimate line). No competitor claims, discounts, ratings, or
  "30% thinner"-style stats from references.
- Headline short (≤6 words ideally), body ≥24px-equivalent, CTA verb-first
  ("Coba Sekarang", "Lihat Rutinitasnya"). Write the copy into the QC note so
  it can be audited against the brandkit.

## 6. QC gate (mandatory, per finished image)

| Gate | Check | Evidence |
|---|---|---|
| T1 | Every text region crisp and readable at 100% zoom; zero garble | zoom crops saved in `qc/` |
| T2 | Spelling exact vs brandkit/packshot: product names, claims, tagline, pill | side-by-side crop of packshot label vs restored label |
| T3 | Fonts/colors/radii per brand-tokens.css; ≤2 saturated accents; safe margin kept | token values listed in QC note |
| T4 | No text over busy imagery; contrast readable; overlay zones from the base respected | full-image review |
| T5 | Base image and earlier batches untouched (sha256 before/after); new-version filenames | sha256 log |

One FAIL = fix before delivery. Never deliver an image with generated or
garbled text and call it final.

## 7. Output convention (workplace-tidy)

- New version folder, e.g. `3_Design/BabySkin_Ads_v3_1/` for a revision of v3 —
  never overwrite the base folder.
- Files: `<Brand>_<Campaign>_v3_1_01_<Concept>.png` … plus the editing script(s)
  (`overlay.py` or per-image scripts), `fonts-cache/`, `qc/` zoom crops, and
  `YYYY-MM-DD_<Campaign>_v3_1_QC.md` (honest: what was restored, what copy was
  written, gate results, anything still limited).
- Attach the finished images where the team coordinates; `99_Output` only
  after the person approves.

## 8. Provenance

- Lessons encoded: Dermally batches 2–3 (2026-12-03) — fine-print garble in
  4/5 images despite retries; retry identity drift (cap color); packshot
  marketing overlays copied unless excluded; empty overlay zones by design.
- Verified toolchain: Pillow 11.3.0, fontTools + brotli on the team machine;
  brandkit fonts/assets as listed in §2.
- Companion skills: `image-generation` (scene generation), `brandkit`
  (brand system), `visual-reference-sourcing` (reference QC), `workplace-tidy`
  (file hygiene).
