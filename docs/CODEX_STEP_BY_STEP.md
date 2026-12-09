# Codex, langkah demi langkah: dari nol sampai video + audio

Fokus: **video** (edit footage, animasi dari foto produk, voice-over, musik). Gambar AI = bonus di akhir.
Butuh: aplikasi Codex (langganan ChatGPT), laptop Mac/Windows, akun ElevenLabs (gratis cukup untuk latihan), akun GitHub (opsional).

| # | Langkah | Buka Codex di | Waktu |
|---|---|---|---|
| 1 | Install skill + studio | folder kosong, mis. `Documents/Studio_Video` | ±3 menit |
| 2 | Sambungkan GitHub (MCP) | folder studio | ±2 menit |
| 3 | Sambungkan ElevenLabs | folder studio | ±3 menit |
| 4 | Bikin brand kit | folder studio | ±5–10 menit |
| 5 | Bikin video + audio | **sesi baru** di `3_Video_Animation` | ±15 menit |
| 6 | Revisi | sesi yang sama | bebas |
| B | Bonus: gambar AI | **sesi baru** di `2_Image_Generation` | bebas |

Kenapa install dulu: brand kit dibuat oleh skill `brand-kit-builder`, jadi skill harus terpasang sebelum langkah 4.
Codex akan sering minta izin (akses internet, menulis ke folder skill, install Node/ffmpeg). Baca, lalu **Approve** kalau memang sesuai yang kamu minta.

---

## 1. Install skill + studio

Taruh dulu bahan brand kamu (logo, foto produk, guideline PDF, rekaman HP) di subfolder `0_Source` di folder studio. Boleh kosong.

```text
Siapkan Content Studio (fokus video) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness ke Codex di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin akses internet kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .
2. Jalankan cek studio dari skill studio-setup (~/.codex/skills/studio-setup/scripts/check_studio.py) dan tunjukkan tabelnya. Kalau Node.js atau ffmpeg belum ada, tawarkan perintah install resmi untuk OS saya dan tunggu persetujuan.
3. Jangan bikin brand kit, gambar, atau video dulu. Itu langkah berikutnya.
```
✓ Berhasil kalau: tabel cek studio menulis skill core/image/video OK dan folder `1_Brand`, `2_Image_Generation`, `3_Video_Animation` muncul.

## 2. Sambungkan GitHub (MCP)

Untuk apa: Codex bisa baca repo skill, cek update, dan menyimpan project kamu ke GitHub.

```text
Sambungkan GitHub ke Codex.
1. Pasang plugin GitHub resmi Codex: jalankan `codex plugin add github@openai-api-curated` (minta izin kalau perlu). Kalau perintah codex tidak ada atau plugin tidak ditemukan, pandu saya lewat menu Plugins di aplikasi Codex.
2. Setelah terpasang, minta saya login GitHub di browser.
3. Kalau plugin tidak tersedia di akun saya, pakai GitHub CLI sebagai gantinya: cek `gh --version`, tawarkan cara install kalau belum ada, lalu `gh auth login --web`.
4. Tes: tampilkan 5 file teratas di repo tansilandre/manse-currated-skills.
```
✓ Berhasil kalau: Codex bisa menampilkan isi repo itu.

## 3. Sambungkan ElevenLabs (suara)

Cara utama: **API key di file `.env`** (sudah diuji untuk voice-over, musik, SFX, transkrip). Ambil key di elevenlabs.io → Developers → API Keys.

```text
Sambungkan ElevenLabs untuk suara video.
1. Cek file .env di root studio ini tanpa menampilkan isinya (cukup nama variabelnya). Kalau sudah ada ELEVENLABS_API_KEY atau ELEVENLABS_APIKEY yang terisi, lanjut ke langkah 3.
   Kalau belum: buat .env (atau, kalau .env sudah ada, JANGAN ditimpa; tambahkan saja di baris terakhir) satu baris: ELEVENLABS_API_KEY=
   Jangan minta saya menempel key di chat, dan jangan pernah menampilkan isi .env.
2. Bilang ke saya untuk membuka file .env itu di TextEdit/Notepad dan menempel key setelah tanda =. Tunggu saya bilang "sudah".
3. Tes pakai skill video-animation: jalankan scripts/elevenlabs_audio.py quota dan voices --search indonesian (minta izin akses internet kalau perlu). Tunjukkan sisa credit dan 3 voice bahasa Indonesia.
4. Kalau saya minta MCP juga: jalankan `codex mcp add elevenlabs --url https://api.elevenlabs.io/v1/mcp`, lalu saya login di browser yang terbuka.
```
✓ Berhasil kalau: muncul sisa credit dan daftar voice. Cek studio menulis "audio ElevenLabs: OK".

## 4. Bikin brand kit

```text
Bikin brand kit untuk [nama brand] pakai skill brand-kit-builder.
Bahan saya ada di 0_Source/ [dan website/Instagram: link]. Tanya maksimal 6 hal, masing-masing dengan jawaban usulan.
Tulis ke 1_Brand/Brand_Kit_v1.0/ dan 1_Brand/Brand_Profile_v1.0.md. Tandai yang belum bersumber sebagai ASUMSI.
Untuk video: isi gaya gerak, gaya caption, mood musik, dan usulkan 2-3 voice ElevenLabs bahasa Indonesia yang cocok (pakai elevenlabs_audio.py voices). Saya pilih satu.
Jalankan check_kit.py, lalu tunjukkan ringkasan untuk saya setujui.
```
✓ Berhasil kalau: ada `1_Brand/Brand_Profile_v1.0.md` dengan palet, gaya video, klaim bersumber, dan voice terpilih.

## 5. Bikin video + audio

Buka **sesi Codex baru** di folder `3_Video_Animation` (skill dan aturan folder terbaca di sesi baru). Pilih salah satu.

**5A. Dari foto produk (tanpa rekaman)**
```text
Kamu studio video saya. Ikuti AGENTS.md di folder ini dan skill video-animation.
Bikin video Product Reveal 15 detik untuk [nama brand] dari foto produk di ../0_Source (dan gambar di ../2_Image_Generation/99_Output kalau ada).
Pesan: [1 kalimat]. CTA: [ajakan]. Platform: Reels/TikTok 9:16.
Alurnya:
1. Script + shot list dulu, tunggu oke saya.
2. Voice-over per shot pakai voice dari Brand Profile, musik latar ElevenLabs 20 detik tanpa fade-out, SFX lembut. Laporkan credit yang terpakai.
3. Bangun di Remotion pakai starter skill, render stills frame kunci, tunggu oke saya.
4. Render mp4, master audio ke -18 LUFS kalau perlu, cek video_gate.py, lalu salin final ke 99_Output.
```

**5B. Dari rekaman kamu bicara (talking head)**
Taruh rekaman HP (vertikal, 20–60 detik) di `0_Source` dulu.
```text
Kamu studio video saya. Ikuti AGENTS.md di folder ini dan skill video-animation.
Edit rekaman saya ../0_Source/[nama file].mp4 jadi reels [30] detik:
1. Transkrip pakai ElevenLabs speech-to-text, koreksi nama brand, usulkan bagian yang dipakai (buang jeda dan salah ucap). Tunggu oke saya.
2. Caption per kata dengan font brand, B-roll foto produk saat produk disebut (caption pindah ke atas saat B-roll), musik latar tipis.
3. Stills dulu, tunggu oke saya. Lalu render, master ke -18 LUFS, cek video_gate.py, final ke 99_Output.
```
✓ Berhasil kalau: ada mp4 di `99_Output` dan Gate Report menulis **LOLOS** (ukuran 1080x1920, sekitar −18 LUFS, tidak ada bagian beku).

## 6. Revisi

```text
Feedback saya: 1. [..] 2. [..] 3. [..]. Bikin versi baru (jangan timpa yang lama), stills dulu, lalu render dan cek gate.
```

## B. Bonus: gambar AI (Codex)

Buka **sesi Codex baru** di `2_Image_Generation`:
```text
Kamu studio Image Generation saya. Ikuti AGENTS.md di folder ini dan skill image-generation.
Cek cepat (tool image_gen, Brand Profile, foto produk), lalu tawarkan 3 ide gambar untuk video saya (scene tanpa teks + cutout produk transparan). Simpan yang saya setujui ke 99_Output dan catat di Handoff_Log.
```
Gambar yang disetujui otomatis bisa dipakai sesi video (langkah 5A).

---

## Kalau stuck

| Masalah | Coba ini |
|---|---|
| Codex minta izin terus | Normal. Baca, Approve kalau sesuai |
| Skill tidak kebaca | Buka sesi baru. Minta: "cek studio aku pakai skill studio-setup" |
| Node/ffmpeg belum ada | Biarkan Codex install (Approve), ketik password laptop kalau diminta |
| ElevenLabs gagal | Cek `.env` di root studio berisi `ELEVENLABS_API_KEY=...`, buka sesi baru. Jangan tempel key di chat |
| Plugin GitHub tidak ada | Pakai GitHub CLI: `gh auth login --web` |
| Render pertama lama | Remotion download browser sekali (±1–2 menit) |
| Loudness FAIL di gate | Minta: "master audio ke versi baru pakai master_audio.py, lalu gate lagi" |

## Catatan uji (2026-12-09)

- **Install, studio, cek:** diuji dari `main` di home Codex bersih (macOS).
- **ElevenLabs via `.env`:**
  - Voice-over, musik, SFX dan speech-to-text diuji live.
  - Video demo Dermally lolos gate di −18,0 LUFS.
  - Talking head lolos di −17,8 LUFS setelah master.
- **ElevenLabs MCP:** `codex mcp add` berhasil dan Codex langsung membuka login browser (OAuth). Pemakaian tool MCP-nya sendiri belum diuji.
- **GitHub:** plugin `github@openai-api-curated` ada di katalog akun Codex yang login. Di home tanpa login, plugin tidak ditemukan, jadi fallback-nya GitHub CLI.
- **Belum diuji di Windows asli.**
