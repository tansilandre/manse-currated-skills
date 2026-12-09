# Resep prompt `image_gen`

Prompt ke model ditulis dalam bahasa Inggris (hasil paling stabil). Penjelasan ke user tetap Indonesia.
Ganti `<…>` dengan isi dari brief dan Brand Profile. STYLE BLOCK dan NEGATIVE BLOCK ditempel apa adanya.

## Template dasar

```
Use case: <product-mockup | photorealistic-natural | illustration | ...>
Goal: <satu kalimat tujuan, mis. vertical social post hero for a gentle baby wash>
Subject: <produk/orang/objek utama>
Product identity (must match the reference exactly): <shape, cap, colors, label layout, main label text>
Scene: <tempat, permukaan, properti minimal>
Composition: <framing, posisi produk, rule of thirds, negative space top third for headline>
Camera: <lens feel 50mm/85mm/macro, angle eye-level/top-down, depth of field>
Lighting: <soft window daylight from left, gentle shadows>
Palette: <HEX dari Brand Profile, max 2 saturated accents>
Materials & texture: <linen, matte ceramic, water droplets, ...>
Style: <STYLE BLOCK>
Avoid: <NEGATIVE BLOCK>, any text, letters, logos, watermarks
Output: <1024x1536 portrait>
```

## Resep cepat

### 1. Hero produk (dari packshot)
Muat packshot dengan `view_image`, sebut sebagai identitas produk.
```
Keep the product exactly as in the reference image (shape, cap, colors, label layout, proportions).
Build a completely new scene around it: <scene>. Product centered lower third, slight 3/4 angle,
soft daylight from the left, gentle contact shadow, generous empty space in the top third.
Style: <STYLE BLOCK>. Avoid: <NEGATIVE BLOCK>, extra products, changed label, any new text.
```

### 2. Lifestyle (orang + produk)
```
Candid lifestyle moment: <who> <doing what> in <where>, product visible but not posed, natural skin texture,
hands anatomically correct with five fingers, eye-level 50mm look, shallow depth of field.
Style: <STYLE BLOCK>. Avoid: <NEGATIVE BLOCK>, stock-photo smiles, distorted hands.
```

### 3. Flat lay
```
Top-down flat lay on <surface>, product plus 3–4 supporting props <props>, balanced asymmetric layout,
even soft light, crisp edges, empty band at the bottom for copy. Style: <STYLE BLOCK>.
```

### 4. Cutout produk untuk animasi (latar transparan)
```
The product from the reference image, isolated, on a fully transparent background, straight-on view,
evenly lit, clean edges, no shadow, no reflection, nothing else in frame.
```
Cek hasil dengan `image_qc.py`: kolom Alpha harus "ya", idealnya dengan persentase transparan.

### 5. Plate latar (untuk parallax di video)
Pakai prompt scene yang sama dengan hero, ganti subjek:
```
The exact same scene, lighting and camera as before, but with the product removed: empty surface where the
product stood, nothing new added.
```
Lebih stabil kalau dikerjakan sebagai edit dari hero yang disetujui (target edit), bukan generate baru.

### 6. Detail/tekstur (insert video)
```
Macro close-up of <texture: cream swirl / foam / fabric>, soft light, shallow depth of field, palette <HEX>,
no product label visible, no text.
```

## Varian yang benar-benar berbeda

| Varian | Ubah ini | Jangan cuma ubah |
|---|---|---|
| A | Hero close-up, produk besar | kata sifat ("bright" → "luminous") |
| B | Lifestyle, ada manusia/tangan | warna latar sedikit |
| C | Flat lay / top-down | sudut kamera 5° |

## Revisi satu perubahan

Sebut apa yang tetap, lalu satu perubahan:
```
Keep everything identical (composition, product, lighting, palette). Change only: <the left hand now holds the bottle naturally with five fingers>.
```

## Teks di gambar

Default: **tidak ada teks** di scene. Untuk iklan jadi, ikuti skill `image-editing` (copy persis di prompt, klaim dari whitelist, retry dan pilih yang terbaik, cek ejaan dengan zoom).
