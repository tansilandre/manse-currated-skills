---
name: product-ads-reel
description: "Format iklan produk vertikal 15-30 detik: hook 1.5 detik, satu benefit, satu CTA, klaim hanya dari whitelist di brandkit brand, tanpa video model. Pakai saat membuat video iklan produk, product ad, reels promosi, atau mengubah iklan statis jadi video. Trigger: video iklan, product ad, reels iklan, iklan produk, video promosi, ads video, iklan vertikal."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: product-ads
  updated: 2026-12-04
  source: https://buildwithyerke.com/guides/paper-reels-script/
  tags: [ads, reels, product, hook, cta, vertical]
---

# Product Ads Reel

Format iklan produk vertikal 15–30 detik. Semua aturan dari studio video Yerke, diterapkan ke produk nyata dengan packshot yang sudah approved. **Tidak butuh video model.**

## Prasyarat (jangan mulai tanpa ini)

- Packshot / base image produk yang **sudah approved** (bukan draft).
- Daftar klaim brand yang boleh dipakai (whitelist), diambil dari brandkit brand di `0_Source/`. Klaim di luar whitelist tidak masuk, walau benar.
- Satu audience dalam satu kalimat.
- Satu benefit utama. Kalau ada dua, pilih satu; yang lain jadi video berikutnya.
- Target network dan durasi.

## Struktur 15–30 detik

| Detik | Isi | Aturan |
|---|---|---|
| 0.0–1.5 | Event fisik terlihat: produk masuk, botol berputar, tetesan jatuh, tekstur terlihat | Frame 0 chest-up/close pada produk, bukan jalanan. Wajah/aksi di detik pertama. Satu event ≤ 1.5 s |
| 1.5–3.0 | Hook line diucapkan | Kata pertama setelah event, bukan sebelum |
| 3.0–10.0 | Satu benefit, dibuktikan visual (tekstur, sebelum-sesudah, bahan) | Satu pikiran per scene, satu pusat |
| 10.0–20.0 | Bukti kedua atau rutinitas pemakaian | Screenshot/tekstur bergerak tiap 1.5–3 s, tidak pernah diam |
| 20.0–27.0 | CTA jelas | Satu CTA, bukan tiga |
| 27.0–30.0 | End card + logo | Bagian atas frame tidak kosong |

Kalau 15 detik: hook 0–1.5, benefit 1.5–9, bukti 9–13, CTA 13–15.

## Aturan hook iklan

- **Satu angka + satu reversal** lebih kuat daripada tiga benefit. "Kulit kering 12 jam. Kami ubah jadi 1 kali pakai."
- Premis diucapkan atau di-caption ≤ 2 s.
- Tidak ada text card menutupi aksi sebelum 3 s.
- Frame pertama = cover feed; harus terbaca sebagai thumbnail di feed.
- Cahaya hangat pada produk; neon dingin hanya background.

## Klaim

- Ambil hanya dari whitelist klaim di brandkit brand (`0_Source/`, mis. bagian klaim atau brandkit §6). Jangan menyalin klaim dari brand lain atau dari contoh. Kalau ragu, anggap tidak boleh.
- Contoh (brandkit Dermally, lini bayi): `pH 5.5`, `Allantoin & Squalane`, `teruji dermatologis`. Untuk brand lain, pakai daftar dari brandkit brand itu sendiri.
- Klaim yang butuh angka harus punya sumber di `SOURCES.md`.
- Jangan membuat klaim medis, "menyembuhkan", "100% aman", atau perbandingan dengan merek lain tanpa sumber.

## Visual

- Produk adalah hero: packshot nyata, bukan ilustrasi.
- Cutout 3D hanya untuk objek pendukung (daun, droplet, tekstil) — transparan + shadow.
- Satu accent colour per video, konsisten dengan palette brand.
- Safe zone 1080×1920: x 120–950, y 246–1620. Elemen diam tidak keluar; hanya motion boleh.
- **Dilarang:** white placeholder card, stamp, pixel art, gambar tangan produk, phone berisi screenshot desktop, teks hasil image model (teks ditambahkan di Remotion).

## Suara

- Voice-over hangat dan dekat, atau tanpa voice dengan caption kuat.
- Sound by event: produk masuk (whoosh), tekstur (tick), angka (hit), CTA (swell).
- Efek 18 dB di bawah voice; music bed satu atau tidak sama sekali.
- Tidak ada sound untuk gerakan kecil.

## Langkah kerja

1. **Brief** — audience, benefit tunggal, network, durasi, packshot approved.
2. **Script + hook storyboard** — Gate 1. Tulis `HOOK.md` (frame 0, gerakan pada kata mana).
3. **Voice + word timings** — kunci voice; transkrip untuk animasi kata.
4. **Scene plan** — satu baris per scene, mengikuti aturan di atas.
5. **Material** — packshot, tekstur, screenshot, cutout (dengan link sumber).
6. **Build Remotion** — scene dari satu reference clip, sound by event.
7. **QC** — checklist `video-qc-checklist`; reviewer blokir hanya dengan bukti.
8. **Gate 2** — review per frame + pilih cover.
9. **Render sekali** — 1080×1920, 30 fps, H.264, AAC; cover 3:4.
10. **Gate 3** — final approve, lalu publish (lihat `video-release-publish`).
11. **Retro** — perbaikan library/checklist.

## Output

```text
<Topic>_VideoAds_v1/
├── 1_Script/SCRIPT_v1.0.md, SOURCES.md, HOOK.md
├── 2_Timing/voice.wav, words.json
├── 3_Material/  (+ SOURCES.md per file)
├── 4_Scenes/SCENE_PLAN.md, stills/
├── 5_Review/notes.md, covers/
└── 99_Output/*.mp4, cover.jpg, POST.md
```

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Tiga benefit dalam 15 s | Tidak ada yang diingat | Satu benefit per video |
| Produk muncul setelah 3 s | Penonton sudah lewat | Produk terlihat di frame 0 |
| Klaim di luar whitelist | Rilis berisiko | Buang klaim |
| Teks dibuat image model | Garble, harus rework | Teks ditambahkan di Remotion |
| CTA tiga sekaligus | Tidak ada aksi | Satu CTA |

Provenance: adaptasi dari https://buildwithyerke.com/guides/paper-reels-script/ , https://buildwithyerke.com/guides/cartoon-reels-script/ , https://buildwithyerke.com/downloads/free-preview-paper-videos.txt (2026-12-04).
