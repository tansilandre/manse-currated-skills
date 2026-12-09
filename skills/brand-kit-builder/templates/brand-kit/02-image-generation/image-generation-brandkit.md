# <Nama Brand> — Image Generation Kit v1.0

Untuk sesi `2_Image_Generation` (tool `image_gen` di Codex). STYLE BLOCK dan NEGATIVE BLOCK di bawah disalin **persis** ke Brand Profile §4 dan §5. Tanda `[ASUMSI]` tidak pernah ditaruh di dalam blok kode, karena blok itu ditempel ke prompt.

## 1. Cara pakai

1. Pilih resep di §7.
2. Tempel STYLE BLOCK (§3) apa adanya di akhir prompt, lalu NEGATIVE BLOCK (§4) sebagai kalimat "Avoid: ...".
3. Ada produk? Muat packshot dari §5 dengan `view_image` sebagai **identitas produk**, bukan sebagai komposisi.
4. Teks, logo, harga, dan klaim tidak digenerate. Ditempel belakangan (tahap iklan jadi di sesi gambar, atau di Remotion).
5. Reference = panduan gaya. Scene selalu dibuat baru.

## 2. Palet prompt-ready

| Nama di prompt (Inggris) | HEX | Pakai untuk |
|---|---|---|
| <warm off-white> | <HEX> | <latar, kain> |
| <terracotta> | <HEX> | <aksen kecil, props keramik> |
| <sand beige> | <HEX> | <permukaan, pedestal> |

Aturan: maksimal 2 warna kuat per scene; sisanya netral dari tabel ini. Sumber: <palet di 01-general §5>

## 3. STYLE BLOCK

```
Style: <medium, mis. editorial product photography>. <cahaya, mis. soft diffused morning daylight, gentle shadows>, <mood, mis. warm, calm, honest>. Palette limited to <name #HEX>, <name #HEX> and <name #HEX>, with small <name #HEX> accents. <material/permukaan>. <komposisi: large negative space for a headline>, <aturan props: minimal props, no clutter>.
No text, no letters, no logo, no watermark in the generated image.
```

Status: <sumber: ... / [ASUMSI]>

## 4. NEGATIVE BLOCK

```
text, letters, logo, watermark, <gaya yang bertentangan dengan brand, mis. neon, dark moody, cold clinical blue, purple gradient>, clutter, harsh shadows, distorted hands, extra fingers, warped label
```

Status: <sumber: ... / [ASUMSI]>

## 5. Identitas produk (per SKU)

| Produk / SKU | Packshot | Bentuk & bahan kemasan | Warna kemasan (HEX) | Teks label utama (persis) | Sumber |
|---|---|---|---|---|---|
| <nama varian> | `../assets/packshots/Packshot_<Nama>_v1.0.jpg` | <botol pump putih matte 250 ml, tutup biru muda> | <#HEX tutup, #HEX label> | <"teks persis di label"> | <packshot + website> |

Kalimat wajib di prompt mode packshot:
"keep the product exactly as in the reference image: shape, colors, label layout, proportions; build a completely new scene around it".

Packshot kurang bagus (latar ramai, miring, buram, < 1000 px)? Jangan diperbaiki di sini. Tulis Asset Request untuk sesi gambar (lihat skill `brand-kit-builder`, bagian hand-off).

## 6. Aturan komposisi

| Hal | Aturan | Sumber |
|---|---|---|
| Ruang kosong | <sepertiga atas kosong untuk headline> | <...> |
| Posisi produk | <sepertiga kiri/kanan, utuh, tidak terpotong> | <...> |
| Kamera | <eye level, 50 mm; flat lay 90° untuk set> | <...> |
| Cahaya | <cahaya pagi dari kiri, bayangan lembut> | <...> |
| Latar & props boleh | <kayu terang, linen, daun asli> | <...> |
| Latar & props dilarang | <logo merek lain, props plastik murahan> | <...> |
| Orang / tangan | <boleh tangan, wajah tidak wajib; representasi orang Indonesia> | <...> |
| Ukuran default | 1024x1536 vertikal · 1024x1024 feed · 1536x1024 banner | skill image-generation |

## 7. Resep prompt

### A. Hero produk

```
<prompt dalam bahasa Inggris: scene built from scratch, produk dari packshot, latar, cahaya, ruang kosong untuk headline>
```

### B. Lifestyle / dipakai

```
<prompt: momen pemakaian nyata, tangan/orang, latar rumah/toko, tanpa teks>
```

### C. Detail / tekstur

```
<prompt: close-up bahan/tekstur, tanpa label, untuk insert video 0,5–1 detik>
```

### D. Latar kosong untuk teks / video

```
<prompt: scene yang sama tanpa produk, plate untuk parallax atau slide teks>
```

Setiap resep + STYLE BLOCK + "Avoid: " NEGATIVE BLOCK.

## 8. Do / Don't

| Do | Don't |
|---|---|
| <...> | <...> |
