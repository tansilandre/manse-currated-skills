---
name: video-animation
description: "Workflow studio video di Codex atau Claude Code: edit footage asli (potong jeda, caption per kata, B-roll) dan animasi dari gambar (Ken Burns, parallax cutout, kinetic text, product reveal) dengan Remotion, audio dari ElevenLabs (voice-over, musik, SFX, transkrip) → stills → render mp4 → QC terukur dengan video_gate.py → final di 99_Output. Pakai di folder 3_Video_Animation, atau saat user minta edit video, bikin reels/TikTok/shorts/iklan video, kasih caption/subtitle, voice-over atau musik, menganimasikan gambar, mengubah gambar jadi video, atau membuat klip AI dari start frame di Google Flow (Veo / Omni, hemat credit di 360p)."
metadata:
  version: 2.2.0
  works-with: image-generation, video-script-director, product-ads-reel, remotion-video-build, video-qc-checklist, video-release-publish, video-word-timings, video-worktree-hygiene, watch
---

# Video Animation — studio video (Codex / Claude Code)

Kamu menjalankan sesi video di Content Studio, di Codex atau Claude Code (alur dan perintahnya sama). Bahanmu: footage asli milik user dan gambar yang sudah disetujui sesi gambar. Kamu mengeditnya dengan Remotion, lalu membuktikan kualitas dari file hasil render.

Bahasa ke user: Indonesia santai. Angka QC selalu dari file mp4 hasil encode, bukan dari kode.

## 0. Sebelum mulai (sekali per sesi)

1. Baca `AGENTS.md` di folder ini, `../AGENTS.md`, dan Brand Profile terbaru `../1_Brand/Brand_Profile_v*.md`.
2. Cek alat dan tunjukkan outputnya: `node --version` (≥ 18), `npm --version`, `ffmpeg -version`, `ffprobe -version`. Audio: cek akses ElevenLabs (`scripts/elevenlabs_audio.py quota`, key dari `.env`) atau MCP ElevenLabs; detail di `references/elevenlabs-audio.md`.
   Kurang? Sebutkan perintah resmi untuk OS user dan tunggu persetujuan sebelum memasang.
3. Lihat bahan: footage di `../0_Source/` dan `3_Assets/3_Footage/`, gambar di `../2_Image_Generation/99_Output/` (baca `Handoff_Log.md` kalau ada), klip AI di `3_Assets/4_AI_Clips/`.
4. Laporkan singkat: alat siap / kurang, jumlah footage dan gambar siap pakai, Brand Profile yang dipakai.
5. Di Claude Code: Claude tidak bisa membuat gambar AI. Kalau butuh gambar baru, tulis Asset Request untuk sesi Codex, atau pakai foto/footage milik user.

## 1. Format siap pakai (tawarkan ini kalau user belum punya ide)

| Format | Durasi | Bahan minimum | Gerak utama |
|---|---|---|---|
| Product Reveal | 15 s | 1 hero + 1 cutout produk | hook 0–1,5 s, push-in, produk masuk dengan spring, CTA |
| Ken Burns Story | 15–30 s | 3–5 scene bersih | pan/zoom pelan per scene + kinetic caption per kalimat |
| Parallax Pop | 8–12 s | plate latar + cutout produk | dua lapis bergerak beda kecepatan, bayangan ikut |
| AI Shot Reel (Google Flow) | 15 s | 4–5 start frame 9:16 + akses Flow + batas credit | gerak nyata dari model video (busa, tangan, kamera), dirangkai dan diberi teks di Remotion. Lihat `references/google-flow.md` |
| Ads to Reel | 10–20 s | 3–6 iklan jadi | slide masuk bergantian, highlight klaim, end card |
| Texture Loop | 6–8 s, loop | 1 detail/tekstur | drift halus, frame terakhir = frame pertama |
| Talking Head Recut | 30–60 s | 1 rekaman bicara (HP oke) | buang jeda & salah ucap, caption per kata, B-roll dari sesi gambar |
| Review Produk | 20–40 s | rekaman produk + packshot | potong ke momen terbaik, sisip close-up, klaim di teks layar |

Iklan produk ikuti juga skill `product-ads-reel` (hook 1,5 s, satu benefit, satu CTA, klaim hanya dari whitelist).
Footage asli: lihat bagian 4b.

## 2. Alur per video (3 gate)

### Langkah 1 — Brief → `1_Brief/Brief_<Nama>_vX.Y.md`
Tujuan, platform, durasi, format (tabel di atas), satu pesan utama, CTA, klaim yang dipakai (dari whitelist), musik/voice ya/tidak.
Brief satu kalimat? Isi sisanya dengan default (bagian 6) dan tandai "(default)".

### Langkah 2 — Script & shot list → `2_Script/Script_<Nama>_vX.Y.md`
Ikuti skill `video-script-director` (hook 0–3 s, tiga beat). Tabel shot:

```
| # | Waktu | Gambar (path) | Gerak | Teks layar | Sound event |
|---|---|---|---|---|---|
| 1 | 0.0–1.5 | 1_From_Image/Hero_v1.0.png | push-in 100→108%, cutout masuk spring | "Kulit bayi sensitif?" | whoosh lembut |
```
Tandai shot yang butuh gambar baru.

**GATE 1:** tunjukkan script + shot list, tunggu "oke".

### Langkah 3 — Bahan → `3_Assets/`
- Salin gambar terpilih dari `../2_Image_Generation/99_Output/` ke `3_Assets/1_From_Image/` (jangan ubah aslinya). Catat sumber + sha256 di `3_Assets/Assets_Log.md`.
- Gambar kurang? Tulis `5_Review/Asset_Request_<Nama>_vX.Y.md` (format bagian 3) dan minta user menempelkannya ke sesi gambar. Sambil menunggu, kerjakan shot lain.
- Audio di `3_Assets/2_Audio/`: voice-over, musik, dan SFX dari ElevenLabs (`references/elevenlabs-audio.md`), atau file lain yang lisensinya jelas (catat sumber + lisensi).

### Langkah 4 — Build Remotion → `4_Edit/<Nama>/`
- Satu video = satu folder project. Starter lengkap dan perintahnya ada di `references/remotion-starter.md`.
- Salin bahan yang dipakai ke `4_Edit/<Nama>/public/` (Remotion membaca file lewat `staticFile()`).
- Ikuti aturan craft di skill `remotion-video-build`: satu style family per video, tidak ada yang benar-benar diam, safe zone 1080×1920 x 120–950 / y 246–1620 untuk elemen diam, satu accent colour.
- Catat versi paket di `4_Edit/<Nama>/VERSIONS.md` (`npx remotion versions`).

### Langkah 5 — Stills → `5_Review/stills/`
Render frame awal, tengah, akhir tiap shot dan momen kunci:
```bash
npx remotion still src/index.ts <CompositionId> ../../5_Review/stills/<Nama>_vX.Y_f045.png --frame=45
```
Periksa sendiri (buka gambarnya): teks tidak terpotong/bertabrakan, tidak keluar safe zone, kontras terbaca, produk tidak terpotong, tidak ada frame kosong.

**GATE 2:** tunjukkan stills, tunggu "oke". **Jangan render mp4 sebelum stills disetujui.**

### Langkah 6 — Render → `5_Review/renders/<Nama>_vX.Y.mp4`
```bash
npx remotion render src/index.ts <CompositionId> ../../5_Review/renders/<Nama>_vX.Y.mp4 --codec=h264
```
Versi baru = nama file baru. Tidak pernah menimpa render lama.

### Langkah 7 — QC terukur → `5_Review/Gate_Report_<Nama>_vX.Y.md`
```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/video-animation/scripts/video_gate.py" 5_Review/renders/<Nama>_vX.Y.mp4 --out 5_Review/Gate_Report_<Nama>_vX.Y.md
```
Windows: `py "$env:USERPROFILE\.codex\skills\video-animation\scripts\video_gate.py" ...`
Opsi: `--size 1080x1920 --fps 30 --duration 15 --lufs -18 --tp -1` (default sudah begitu), `--no-audio-ok` kalau video memang tanpa suara.
Script mengukur ukuran, fps, durasi, codec, pix_fmt, audio, loudness (LUFS) + true peak, frame hitam, segmen beku, gerak per 0,2 detik (MAD@5fps), ekor beku, dan sha256.
Loudness FAIL? Master audionya ke file versi baru dengan `scripts/master_audio.py` (dua pass loudnorm, video disalin apa adanya), lalu gate lagi.
Lengkapi dengan checklist manual skill `video-qc-checklist` (teks, ejaan, klaim, sinkron suara).

**GATE 3:** tunjukkan tabel gate + render, tunggu "oke".

### Langkah 8 — Final → `99_Output/`
- Salin ke `99_Output/<Brand>_<Nama>_vX.Y.mp4`, lalu buktikan sha256 sumber = tujuan.
- Untuk rilis (cover, caption per platform, master A/B): skill `video-release-publish`. **Jangan memposting tanpa izin user.**

## 3. Asset Request (untuk sesi gambar)

Tulis di `5_Review/Asset_Request_<Nama>_vX.Y.md`, lalu bilang ke user: "Tempel isi file ini ke sesi Image Generation."

```
# Asset Request — <Nama> v1.0 (dari sesi Video Animation)
Taruh hasil final di 2_Image_Generation/99_Output/1_Clean_Scenes/ dan catat di Handoff_Log.md.

| # | Untuk shot | Jenis | Ukuran | Isi | Wajib |
|---|---|---|---|---|---|
| 1 | Shot 1 | cutout transparan | 1024x1536 | produk <nama>, tampak depan, tanpa bayangan | ya |
| 2 | Shot 1 | plate latar | 1024x1536 | scene Hero_v1.0 tanpa produk | ya |
| 3 | Shot 3 | detail | 1024x1536 | close-up tekstur busa, tanpa label | tidak |

Aturan: tanpa teks di gambar, identitas produk persis packshot, palet Brand Profile.
```

Untuk Google Flow, minta jenis "start frame 9:16 (1080x1920)": satu per shot, produk sudah di dalam frame, sepertiga atas kosong.

## 4. Resep gerak untuk gambar diam

| Gerak | Cara di Remotion | Catatan |
|---|---|---|
| Push-in / Ken Burns | `scale` 1.00→1.08 + sedikit `translate` sepanjang shot | Jangan > 1.15 supaya gambar 1024 px tidak pecah |
| Parallax | plate latar bergerak 40%, cutout 100%, bayangan ikut cutout | Butuh plate + cutout transparan |
| Product reveal | `spring()` untuk masuk, settle dengan creeping 1–2% | Produk tidak boleh terpotong |
| Kinetic text | kata/frasa masuk per beat (opacity + translateY 20 px) | Font dari Brand Profile; teks di safe zone |
| Transisi | cross-fade 6–8 frame, atau match cut | Cut kuat maksimal sekali per ~10 s |
| Loop | frame terakhir = frame pertama (interpolasi kembali ke awal) | Cek dengan still frame 0 vs terakhir |

Gambar 1024×1536 diskalakan ke 1080×1920 (cover). Untuk zoom besar, minta gambar lebih tajam ke sesi gambar.

## 4b. Edit footage asli (talking head, review produk, vlog)

Starter punya komposisi kedua, `Footage` (`src/Footage.tsx` + `src/footageConfig.ts`): memakai bagian footage yang dipilih saja, caption per kata yang sinkron dengan ucapan, dan sisipan B-roll gambar. Footage horizontal otomatis di-crop jadi 9:16.

1. **Footage:** file asli tetap di `../0_Source/` (hanya dibaca). Salin ke `4_Edit/<Nama>/public/talk.mp4`. Cek dulu: `ffprobe` (durasi, fps, resolusi, ada audio).
2. **Transkrip per kata:** `scripts/elevenlabs_audio.py stt` (ElevenLabs speech-to-text, paling cepat), atau skill `video-word-timings` (whisper.cpp, offline). Hasilnya daftar `{text, start, end}` dalam detik dari file sumber. Koreksi nama brand/produk sesuai Brand Profile.
3. **Pilih bagian yang dipakai:** dari transkrip, tulis `cuts` (buang jeda > 0,4 s, "eee", take yang salah). Tunjukkan daftar potongan + kalimatnya ke user sebagai bagian dari Gate 1.
4. **Isi `src/footageConfig.ts`:** `file`, `cuts`, `words`, `broll` (gambar dari `3_Assets/1_From_Image/`, waktu di video hasil), `captionWords` (2–4).
5. **Stills** di momen caption, setiap B-roll, dan tiap sambungan potongan (Gate 2), lalu **render**:
   ```bash
   npx remotion render src/index.ts Footage ../../5_Review/renders/<Nama>_vX.Y.mp4 --codec=h264
   ```
6. **QC** dengan `video_gate.py`. Footage asli sering terlalu pelan/keras: kalau LUFS di luar target, master hasil render dengan `scripts/master_audio.py` ke versi baru.

Aturan footage: jangan potong di tengah kata (pakai batas `start`/`end` dari transkrip), satu teks di layar dalam satu waktu, B-roll tidak menutupi momen wajah yang penting (hook dan CTA).

## 5. Audio, voice, klip AI

- **Voice-over, musik, SFX, transkrip: ElevenLabs.** Ikuti `references/elevenlabs-audio.md` (script `elevenlabs_audio.py`, mix di `src/audioConfig.ts` dengan ducking otomatis, mastering `master_audio.py`). Voice dari Brand Profile; kalau belum ada, tawarkan 2–3 voice dan tanya. Generate hanya yang diminta, laporkan credit.
- Musik/SFX dari sumber lain hanya dengan lisensi jelas (catat di `3_Assets/Assets_Log.md`). Tanpa lisensi = tanpa musik.
- Klip AI dari **Google Flow**: ikuti `references/google-flow.md` (start frame 9:16 berisi produk asli, draft 360p, batas credit dari user, QC label, upscale 720p per klip). Agent yang punya browser tool boleh menjalankan Flow di tab user setelah user menyebut batas credit. Tanpa browser tool, siapkan bahan + prompt lalu pandu user.
- Klip dari aplikasi video generator lain: user membuatnya di aplikasi itu, menaruh mp4 di `3_Assets/4_AI_Clips/`, kamu merangkainya. Jangan memakai API berbayar atau credit tanpa izin dan batas yang jelas.
- Mau meniru gaya video referensi? Tonton dulu dengan skill `watch`, ambil ritme dan struktur, jangan menyalin.

## 6. Default (dipakai kalau brief tidak menyebut)

| Hal | Default |
|---|---|
| Ukuran | 1080×1920 (9:16), 30 fps |
| Durasi | 15 s |
| Codec | h264, yuv420p, aac 48 kHz stereo |
| Loudness | sekitar −18 LUFS integrated (−14 kalau brief minta lebih keras), true peak ≤ −1 dBTP |
| Teks | dalam safe zone, tidak ada teks dalam 120 px dari tepi |
| Musik | tidak ada, kecuali lisensinya jelas |

## 7. Larangan

- Jangan render mp4 sebelum stills disetujui.
- Jangan menimpa versi lama (brief, script, render, final).
- Jangan melaporkan "selesai" tanpa angka dari `video_gate.py`.
- Jangan mengubah file di `../2_Image_Generation/` atau `../0_Source/`.
- Jangan memakai klaim di luar whitelist Brand Profile.
- Jangan memakai credit Google Flow (atau layanan berbayar lain) melewati batas yang user sebut, dan jangan download/ekspor dari Flow tanpa izin.
- Remotion gratis untuk individu dan tim kecil; perusahaan yang lebih besar butuh lisensi (cek https://www.remotion.dev/license). Ingatkan user sekali kalau konteksnya perusahaan.

## 8. Laporan ke user (setiap gate)

```
Video: <Nama> v1.0 · 1080x1920 · 15 s
| Gate | Status | Bukti |
|---|---|---|
| 1 Script | disetujui | 2_Script/Script_<Nama>_v1.0.md |
| 2 Stills | menunggu kamu | 5_Review/stills/ (6 file) |
| 3 Render + QC | - | - |
Langkah berikutnya: <satu kalimat>
```
