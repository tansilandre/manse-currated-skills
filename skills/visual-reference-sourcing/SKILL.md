---
name: visual-reference-sourcing
description: "Cari reference visual berkualitas untuk image generation: ladder sumber di luar Pinterest (Meta Ads Library, TikTok Creative Center, Behance, kanal resmi brand), keyword tajam anti AI-slop, dan QC gate wajib per reference (autentisitas, resolusi, kehadiran produk, kecocokan brief) sebelum reference boleh dipakai untuk generate image. Pakai saat diminta cari reference, harvest pin, riset gaya ads, reference QC, sumber image, atau saat hasil Pinterest busuk."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: research-ops
  domain: visual-reference
  updated: 2026-12-03
  tags: [reference, sourcing, qc, pinterest, ads-library, behance, anti-ai-slop]
---

# Visual Reference Sourcing + QC

Provenance: dibuat 2026-12-03 setelah audit user menemukan reference batch 2 Dermally busuk: pin AI-generated palsu (typo label "DERMATRLOGIST", canvas AI persis 1024x1536), spec-ad yang dikira kampanye resmi, resolusi 720px, dan klaim tanpa sumber. QC lama hanya verifikasi "permalink hidup" — itu tidak cukup. Skill ini mengganti cara cari sumber DAN menambah gate kualitas wajib.

## 0. Aturan keras (tidak bisa ditawar)

- Reference = panduan GAYA saja. Bukan input i2i; output image generation wajib scene baru dari nol.
- Versi baru = folder baru; jangan timpa batch lama.
- Klaim angka/kompetitor yang terlihat di reference TIDAK boleh dipakai ulang tanpa sumber brand sendiri.

## 1. Ladder sumber (urutan wajib; Pinterest paling akhir)

**Tier 1 — iklan nyata yang sedang tayang / kampanye resmi:**
- Meta Ads Library: https://www.facebook.com/ads/library/ — cari nama brand/page atau keyword; filter negara (Indonesia atau semua); sebagian besar publik tanpa login. Catat URL ad + tanggal + screenshot.
- TikTok Creative Center Top Ads: https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en — iklan nyata bermetrik; filter industry & negara; publik.
- Kanal resmi brand: situs/newsroom, Instagram resmi, YouTube campaign — kampanye asli dan packshot resmi.

**Tier 2 — karya profesional terkurasi (kerja manusia, bukan AI):**
- Behance: https://www.behance.net/search/projects?search=baby+skincare+campaign — buka halaman proyeknya: ada process/WIP shots = bukti kerja manusia; kredit desainer wajib dicatat.
- Dribbble, Ads of the World (adsoftheworld.com), LBBOnline, Campaign Brief — kampanye terkurasi editorial.

**Tier 3 — Pinterest HANYA bila tier 1-2 kurang:** signed-in, keyword tajam (§2), filter AI-slop (§3 G1) diperketat, dan tier sumber dicatat jujur di research.md.

Jangan pernah mulai dari grid pencarian publik Pinterest dengan keyword generik.

## 2. Keyword playbook

- Keyword generik konsumen ("baby skin ads", "baby skincare") = kolam AI-slop. Hindari sebagai query utama.
- Pakai nama brand + istilah kampanye: "Mustela baby campaign", "Cetaphil baby advertising", "Himalaya baby wash ad".
- Pakai istilah industri: "baby skincare product photography", "infant lotion key visual", "baby wash packshot", "skincare advertising campaign", "baby skincare editorial".
- Bahasa Inggris utama + variasi Indonesia: "iklan baby skincare", "foto produk bayi", "kampanye skincare bayi".
- Di Ads Library / Creative Center: query brand langsung (Cetaphil Baby, Mustela, Himalaya Baby, Sebamed Baby, Pigeon, Cussons Baby) — iklan kompetitor yang benar-benar tayang adalah reference gaya terbaik.
- Catat per panen: query, platform, URL, tanggal akses, jumlah kandidat.

## 3. QC gate wajib per kandidat (sebelum masuk shortlist)

Nilai G1-G5. Satu FAIL = tolak dari 5 final (boleh disimpan sebagai cadangan berlabel FAIL, tidak boleh diteruskan ke tahap generate image).

- **G1 Autentisitas / anti AI-slop:** zoom microtext label & headline — typo/garble = FAIL (contoh nyata: "DERMATRLOGIST"). Red flag: canvas AI persis (1024x1536, 1536x1024, 1024x1024, 2048x2048) atau upscale 2:3 tanpa sumber asli; fisika mustahil / plush terlalu sempurna; bayi stock generik. Silang-cek: kampanye yang sama ada di kanal resmi brand, atau halaman Behance punya process shots. Ragu = FAIL.
- **G2 Resolusi:** sisi terpendek >= 1000 px (target >= 1200). 720p = FAIL. Cek dengan Pillow, `identify` (ImageMagick) atau `sips` (macOS) dan catat angkanya.
- **G3 Kehadiran produk / arah riset:** produk nyata terlihat dengan label terbaca saat zoom (kualitas packshot); ATAU tanpa produk hanya bila brief memang meminta (mis. edu/stat slide) — tulis mana yang berlaku dan alasannya sesuai brief.
- **G4 Cocok brief & pembeda:** cocok konsep yang diminta; tidak mengulang konsep batch sebelumnya (baca daftar konsep lama dari research.md batch lama).
- **G5 Sumber bersih:** watermark tidak menutup subjek; catat klaim kompetitor yang terlihat (dilarang reuse); catat kredit/lisensi dan tier sumber.

Bukti wajib per gate: crop zoom label (folder `qc/`), angka resolusi, URL + tanggal akses, tier sumber. Tanpa bukti, gate tidak dianggap lolos.

## 4. Deliverable (workplace-tidy)

Folder baru `1_Research/<NamaBatch>_Refs_vN/`: `ref_01..ref_05` + `research.md` + `qc/`.

`research.md` wajib memuat:
1. Tabel sumber: tier, query, URL, tanggal akses.
2. Tabel QC G1-G5 per reference dengan bukti (path crop, resolusi, alasan).
3. Breakdown gaya per reference (layout, palet, tipografi, mood, elemen kunci).
4. Adaptasi brand: palet/font ikut brandkit; klaim hanya fakta brand yang bersumber.
5. Daftar konsep batch lama yang tidak boleh diulang.

Hanya reference ALL-PASS yang boleh diteruskan ke tahap generate image. Verifikasi ulang (atau minta user cek) sebelum generate dimulai.

## 5. Login & browser

- Browser-first: pakai tool browser/web apa pun yang tersedia di sesi Codex ini. Kalau tidak ada, minta user membuka halamannya sendiri lalu paste atau simpan screenshot ke folder proyek, dan lanjutkan dari situ.
- Kena login wall: minta user login sendiri di browser-nya. Jangan pernah minta password/code di chat.
- Setelah user login, cek ulang halaman (screenshot/title) sebelum menyimpulkan masih terblokir; sesi login bisa lag.

## 6. Laporan

Laporkan ke user: path folder, tabel QC ringkas, 5 konsep, catatan jujur (reference ditolak beserta alasan, sumber yang gagal diakses), dan path reference final. Jangan generate image di skill ini — itu tahap berikutnya, setelah user approve.
