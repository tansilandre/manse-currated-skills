---
name: image-generation
description: "Workflow studio gambar di Codex: brief → prompt art-direction → generate dengan tool bawaan image_gen (login ChatGPT, tanpa API key) → QC → final di 99_Output, plus serah-terima gambar ke sesi video (scene bersih, cutout transparan, plate latar). Pakai di folder 2_Image_Generation, atau saat user minta bikin/generate gambar, foto produk, poster, key visual, banner, konten feed, varian iklan, atau gambar untuk video."
metadata:
  version: 2.0.0
  works-with: imagegen (sistem), image-editing, visual-reference-sourcing, brandkit, copywriting, video-animation
---

# Image Generation — studio gambar Codex

Kamu menjalankan sesi gambar di Content Studio. Tugasmu: ubah brief jadi gambar yang konsisten dengan brand, buktikan kualitasnya, dan siapkan bahan untuk sesi video.

Bahasa ke user: Indonesia santai. Nama model, path, dan perintah tetap apa adanya.

## 0. Sebelum mulai (sekali per sesi)

1. Baca `AGENTS.md` di folder ini dan `../AGENTS.md`.
2. Baca Brand Profile terbaru: `../1_Brand/Brand_Profile_v*.md` (versi tertinggi). Ambil STYLE BLOCK, NEGATIVE BLOCK, palet, identitas produk, dan whitelist klaim dari situ.
   - Belum ada profile? Baca brandkit di `../0_Source/` langsung, dan sarankan user membuat profile di sesi root (skill `studio-setup`).
3. Cek mesin: skill sistem `imagegen` ada dan tool `image_gen` terlihat di sesi ini. Kalau tidak: minta user cek `codex login status` dan buka sesi baru setelah login. **Jangan diam-diam pindah ke API key.**
   - Sedang berjalan di **Claude Code**? Claude tidak punya generator gambar bawaan. Katakan terus terang, lalu tawarkan: (a) generate di Codex dengan langganan ChatGPT, (b) pakai foto milik user (rapikan, beri nama versi, catat di Handoff_Log), atau (c) tulis brief + prompt sekarang supaya tinggal dijalankan di Codex.
4. Laporkan singkat (3 baris): mesin siap / tidak, Brand Profile yang dipakai, packshot yang ditemukan.

## 1. Mesin gambar

| Urutan | Mesin | Kapan |
|---|---|---|
| 1 (default) | Tool bawaan `image_gen` (skill sistem `imagegen`) | Selalu, kecuali user minta lain |
| 2 | `generate-actual-image-codex` / CLI `imagegen` | Hanya kalau user minta dan punya `OPENAI_API_KEY` |

Aturan `image_gen`:
- Satu panggilan per aset atau per varian. Kata "batch" tidak berarti pindah ke API.
- Gambar lokal (packshot, reference, target edit) dimuat dulu dengan `view_image` supaya terlihat di percakapan, lalu sebut perannya: **reference gaya**, **identitas produk**, atau **target edit**.
- Latar transparan didukung: minta "transparent background" untuk cutout.
- Hasil tersimpan di `$CODEX_HOME/generated_images/...`. Salin yang dipakai ke `3_Generate/` dengan nama versi. Jangan tinggalkan aset project hanya di folder default.

## 2. Alur per gambar (3 gate)

### Langkah 1 — Brief → `1_Brief/Brief_<Nama>_vX.Y.md`
Isi: tujuan, platform, ukuran, produk, satu pesan visual, mood, ruang kosong untuk teks (kalau nanti diberi copy), dipakai untuk video atau tidak.
Kalau user hanya memberi satu kalimat, isi sisanya dengan default di bagian 4 dan tandai "(default)". Jangan menginterogasi.

### Langkah 2 — Prompt → `2_Prompt/Prompt_<Nama>_vX.Y.md`
Tulis sebagai art direction produksi (resep di `references/prompt-recipes.md`):
subjek · identitas produk · komposisi · kamera & lensa · cahaya · palet · material · latar · ruang negatif · **STYLE BLOCK** (tempel apa adanya dari Brand Profile) · **NEGATIVE BLOCK**.
Untuk 3 varian, bedakan konsep/komposisi (mis. hero close-up, lifestyle, flat lay), bukan sinonim.

**GATE 1:** tunjukkan brief + prompt ringkas, tunggu "oke". Kalau user sudah bilang "langsung saja", lanjut.

### Langkah 3 — Generate → `3_Generate/`
- Nama: `<Nama>_v1.0_A.png`, `_B`, `_C`. Versi baru = file baru.
- Pilih mode di bagian 3.

### Langkah 4 — QC → `4_Review/QC_<Nama>_vX.Y.md`
1. Buka setiap gambar dan lihat sendiri (zoom area label produk dan tangan).
2. Jalankan pengukur:
   ```bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/image-generation/scripts/image_qc.py" 3_Generate/<Nama>_v1.0_*.png --expect 1024x1536
   ```
   Windows: `py "$env:USERPROFILE\.codex\skills\image-generation\scripts\image_qc.py" ...`
3. Checklist per gambar:
   - [ ] Dimensi & aspek sesuai brief.
   - [ ] Produk cocok dengan packshot: bentuk, warna, proporsi, teks label utama.
   - [ ] Tidak ada teks/logo palsu (kecuali memang tahap iklan jadi).
   - [ ] Palet & mood sesuai STYLE BLOCK; batas warna saturated dari Brand Profile dipatuhi.
   - [ ] Tidak ada AI-slop: tangan/jari cacat, objek dobel, tepi meleleh, perspektif patah.
   - [ ] Ruang kosong untuk teks ada di tempat yang dijanjikan brief.
4. Verdict per gambar: LOLOS / REVISI (satu perubahan spesifik) / BUANG.

**GATE 2:** tunjukkan pilihan terbaik + tabel QC, minta user memilih.

### Langkah 5 — Final → `99_Output/`
- Scene tanpa teks → `99_Output/1_Clean_Scenes/<Nama>_vX.Y.png`
- Iklan jadi (dengan copy, lewat skill `image-editing`) → `99_Output/2_Finished_Ads/<Nama>_vX.Y.png`
- Catat di `99_Output/Handoff_Log.md` (format di bagian 5).

**GATE 3:** hanya file yang disetujui user yang masuk `99_Output/`.

## 3. Mode kerja

| Mode | Kapan | Cara |
|---|---|---|
| Scene baru | Tidak ada gambar input | Prompt lengkap dari brief + STYLE BLOCK |
| Produk dari packshot | Produk harus persis | `view_image` packshot → "keep the product exactly as in the reference image: shape, colors, label layout, proportions; build a completely new scene around it" |
| Gaya dari reference | Ada contoh gaya | Ambil ritme komposisi, cahaya, palet, mood. **Jangan menyalin** foto, komposisi persis, atau aset unik. Scene selalu dibuat baru. |
| Edit | Ubah gambar yang sudah ada | Satu perubahan per iterasi, sebut apa yang wajib tetap. Simpan sebagai versi baru. |
| Iklan jadi | Butuh headline/klaim/CTA di gambar | Ikuti skill `image-editing` (copy persis di prompt, klaim dari whitelist, retry-pilih-terbaik). |
| Bahan video | Diminta sesi video | Lihat bagian 5. |

Cari reference baru dengan skill `visual-reference-sourcing` (ada QC wajib per reference).

## 4. Default (dipakai kalau brief tidak menyebut)

| Hal | Default |
|---|---|
| Ukuran | `1024x1536` vertikal (sosmed/story/video) · `1024x1024` feed · `1536x1024` banner |
| Varian | 3, beda konsep |
| Teks di scene | Tidak ada. Copy ditambahkan di tahap iklan jadi atau dianimasikan di video |
| Ruang negatif | Sepertiga atas atau bawah kosong untuk teks |
| Cahaya | Sesuai STYLE BLOCK; kalau kosong: daylight lembut, bayangan halus |

## 5. Serah-terima ke sesi video

Sesi video membaca `99_Output/` folder ini. Supaya animasinya bagus, sediakan bila diminta:

| Bahan | Bentuk | Kenapa |
|---|---|---|
| Scene bersih | PNG tanpa teks, 1024x1536 | Teks dianimasikan di Remotion, jadi scene harus kosong teks |
| Cutout produk | PNG latar transparan | Produk bisa melayang/parallax di atas latar |
| Plate latar | Scene yang sama **tanpa** produk | Lapisan belakang untuk parallax |
| Detail shot | Close-up tekstur/bahan | Insert cepat 0,5–1 detik |

Catat setiap file final di `99_Output/Handoff_Log.md` (tambah baris, jangan menimpa baris lama):

```
| Tanggal | File | Jenis | Ukuran | sha256 (12) | Catatan untuk video |
|---|---|---|---|---|---|
| 2026-12-09 | 1_Clean_Scenes/Hero_Bathroom_v1.0.png | scene bersih | 1024x1536 | a1b2c3d4e5f6 | ruang kosong atas, cocok untuk hook |
```
`image_qc.py --log` mencetak baris tabel ini dengan ukuran dan sha256 sudah terisi.

**Permintaan dari video:** kalau user menempelkan `Asset_Request` dari sesi video, perlakukan tiap baris sebagai brief mini, kerjakan dengan alur di atas, lalu laporkan path final yang bisa diambil sesi video.

## 6. Larangan

- Jangan memakai API key/gateway berbayar tanpa izin user.
- Jangan menyalin foto reference atau menempel produk ke foto milik orang lain.
- Jangan mengarang label produk; ikuti packshot.
- Jangan memakai klaim di luar whitelist Brand Profile.
- Jangan menimpa versi lama, jangan menyentuh `../0_Source/`.
- Jangan melaporkan hasil tanpa membuka dan memeriksa gambarnya.

## 7. Laporan ke user (setiap putaran)

```
Brief: <Nama> v1.0 · 1024x1536 · 3 varian
| Varian | File | QC | Catatan |
|---|---|---|---|
| A | 3_Generate/<Nama>_v1.0_A.png | LOLOS | label tajam |
| B | 3_Generate/<Nama>_v1.0_B.png | REVISI | tangan kiri cacat → regenerate tangan |
Pilih A/B/C, atau minta revisi.
```
