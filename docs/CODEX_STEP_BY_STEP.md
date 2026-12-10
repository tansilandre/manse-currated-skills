# Codex, langkah demi langkah: dari nol sampai video + audio

Fokus: **video** (animasi dari foto produk, klip AI Google Flow, voice-over, musik). Gambar AI = bonus di akhir. Tidak perlu merekam diri sendiri.

| # | Langkah | Buka Codex di | Waktu |
|---|---|---|---|
| 0 | Persiapan: akun, aplikasi, tools, produk | - | sebelum workshop |
| 1 | Install skill + studio | folder kosong, mis. `Documents/Studio_Video` | ±3 menit |
| 2 | Masukkan produk (punya sendiri atau Dermally) | folder studio | ±2 menit |
| 3 | Sambungkan GitHub (MCP) | folder studio | ±2 menit |
| 4 | Sambungkan ElevenLabs | folder studio | ±3 menit |
| 5 | Bikin brand kit | folder studio | ±5–10 menit |
| 6 | Video A: Product Reveal dari foto | **sesi baru** di `3_Video_Animation` | ±15 menit |
| 7 | Video B: klip AI Google Flow | sesi yang sama | ±20 menit |
| 8 | Revisi | sesi yang sama | bebas |
| B | Bonus: gambar AI | **sesi baru** di `2_Image_Generation` | bebas |

Pakai Claude Code? Semua prompt sama, kecuali Prompt 1 dan 3: lihat [Jalur Claude Code](#jalur-claude-code-yang-beda-cuma-2-prompt).

Kenapa install dulu: brand kit dibuat oleh skill `brand-kit-builder`, jadi skill harus terpasang sebelum langkah 5.
Codex akan sering minta izin (akses internet, menulis ke folder skill, install tools). Baca, lalu **Approve** kalau memang sesuai yang kamu minta.

---

## 0. Persiapan (lakukan sebelum workshop)

### Akun

| Akun | Untuk apa | Perlu? | Daftar / cek harga |
|---|---|---|---|
| ChatGPT Plus atau lebih tinggi | aplikasi Codex + gambar AI | wajib (jalur Codex) | https://chatgpt.com/pricing |
| Claude Pro atau lebih tinggi | Claude Code (jalur Claude, tanpa gambar AI) | wajib kalau ikut jalur Claude | https://claude.com/pricing |
| GitHub (gratis) | cek update skill, simpan project | disarankan | https://github.com/signup |
| ElevenLabs | voice-over, musik, SFX, transkrip | wajib untuk audio | https://elevenlabs.io/app/sign-up |
| Akun Google + Google Flow | klip video AI (langkah 7) | opsional: Demo Pack berisi klip Flow siap edit | https://flow.google.com |

- Pilih satu jalur: Codex **atau** Claude. Boleh dua-duanya.
- ElevenLabs: paket gratis cukup untuk mencoba voice-over. Musik dan kuota lebih besar bisa butuh paket berbayar, cek https://elevenlabs.io/pricing. Uji coba kami memakai paket Creator.
- Google Flow memakai credit. Jumlah credit tergantung paket Google AI kamu: https://one.google.com/about/google-ai-plans/

### Aplikasi

| Aplikasi | Link |
|---|---|
| Codex (aplikasi desktop) | https://chatgpt.com/codex |
| Claude Desktop (jalur Claude) | https://claude.com/download |
| Google Chrome (untuk Google Flow) | https://www.google.com/chrome/ |

### Tools di laptop

Node.js LTS, ffmpeg, Python 3, Git, GitHub CLI (`gh`). Codex bisa memasangnya untukmu (Prompt 0 di bawah), atau pasang sendiri:

macOS (pasang Homebrew dulu dari https://brew.sh):
```bash
brew install node ffmpeg python git gh
```

Windows (PowerShell, satu per satu):
```powershell
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
winget install Python.Python.3.12
winget install Git.Git
winget install GitHub.cli
```

Linux (Ubuntu/Debian): `sudo apt install ffmpeg python3 git gh`, lalu Node.js LTS dari https://nodejs.org/en/download

**Prompt 0 (opsional, di Codex folder mana saja):**
```text
Cek apakah laptop saya sudah punya Node.js (LTS), ffmpeg, Python 3, Git, dan GitHub CLI (gh). Tampilkan tabel: nama, versi, OK/belum.
Untuk yang belum ada, tunjukkan perintah install resmi untuk OS saya (macOS: Homebrew, Windows: winget) dan tunggu persetujuan saya sebelum menjalankan apa pun.
```

### Produk: pilih satu

| Pilihan | Siapkan |
|---|---|
| **A. Produk sendiri** | Logo (PNG, latar transparan kalau ada), 2–5 foto produk (latar polos lebih baik), guideline atau link website/Instagram kalau ada |
| **B. Produk demo Dermally** | Download **Dermally Demo Pack** dari folder Materi workshop (link/QR dari fasilitator), lalu unzip. Isinya foto produk + guideline, scene siap pakai, brand kit siap pakai, start frame + prompt Google Flow, klip Flow contoh, audio contoh, dan semua prompt versi Dermally (isian `[kurung]` sudah diisi). Untuk latihan saja, jangan diposting sebagai konten resmi Dermally |

---

## 1. Install skill + studio

Buat folder kosong (mis. `Documents/Studio_Video`), buka di Codex, tempel:

```text
Siapkan Content Studio (fokus video) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness ke Codex di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin akses internet kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .
2. Jalankan cek studio dari skill studio-setup (~/.codex/skills/studio-setup/scripts/check_studio.py) dan tunjukkan tabelnya. Kalau Node.js atau ffmpeg belum ada, tawarkan perintah install resmi untuk OS saya dan tunggu persetujuan.
3. Jangan bikin brand kit, gambar, atau video dulu. Itu langkah berikutnya.
```
✓ Berhasil kalau: tabel cek studio menulis skill core/image/video OK dan folder `0_Source`, `1_Brand`, `2_Image_Generation`, `3_Video_Animation` muncul.

## 2. Masukkan produk

Taruh bahanmu ke folder `0_Source` di studio:
- **Produk sendiri:** salin logo, foto produk, dan guideline ke `0_Source`.
- **Dermally:** pindahkan folder hasil unzip `Dermally_Demo_Pack_v2.0` ke dalam `0_Source`.

```text
Masukkan bahan produk ke studio.
- Kalau ada folder Dermally_Demo_Pack di 0_Source: baca README-nya, lalu salin isinya ke folder studio sesuai tabel di README. Jangan ubah atau hapus file aslinya.
- Kalau tidak ada: lihat file di 0_Source (logo, foto produk, guideline). Bilang apa yang sudah cukup untuk brand kit dan video, dan apa yang masih kurang (mis. foto produk latar polos, logo PNG transparan).
Tunjukkan daftar file per folder setelah selesai.
```
✓ Berhasil kalau: Codex menunjukkan foto produk di `0_Source` (dan, untuk Dermally, start frame di `3_Video_Animation/3_Assets/1_From_Image` serta klip di `3_Assets/4_AI_Clips`).

## 3. Sambungkan GitHub (MCP)

Untuk apa: Codex bisa baca repo skill, cek update, dan menyimpan project kamu ke GitHub.

```text
Sambungkan GitHub ke Codex.
1. Pasang plugin GitHub resmi Codex: jalankan `codex plugin add github@openai-api-curated` (minta izin kalau perlu). Kalau perintah codex tidak ada atau plugin tidak ditemukan, pandu saya lewat menu Plugins di aplikasi Codex.
2. Setelah terpasang, minta saya login GitHub di browser.
3. Kalau plugin tidak tersedia di akun saya, pakai GitHub CLI sebagai gantinya: cek `gh --version`, tawarkan cara install kalau belum ada, lalu `gh auth login --web`.
4. Tes: tampilkan 5 file teratas di repo tansilandre/manse-currated-skills.
```
✓ Berhasil kalau: Codex bisa menampilkan isi repo itu.

## 4. Sambungkan ElevenLabs (suara)

Cara utama: **API key di file `.env`** (sudah diuji untuk voice-over, musik, SFX, transkrip). Ambil key di elevenlabs.io → Developers → API Keys.

**Tidak punya akun ElevenLabs?** Lewati langkah ini. Audio contoh dari Dermally Demo Pack sudah ada di `3_Video_Animation/3_Assets/2_Audio` (langkah 2). Di prompt video (6 atau 7b), tambahkan: *Jangan generate audio baru, pakai audio contoh di 3_Assets/2_Audio.*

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

## 5. Bikin brand kit

**Pakai Dermally dan waktu mepet?** Brand kit siap pakai dari Demo Pack sudah disalin ke `1_Brand` di langkah 2. Langkah ini boleh dilewati.

```text
Bikin brand kit untuk [nama brand, mis. Dermally] pakai skill brand-kit-builder.
Bahan saya ada di 0_Source/ [dan website/Instagram: link, mis. https://dermally.co.id]. Tanya maksimal 6 hal, masing-masing dengan jawaban usulan.
Tulis ke 1_Brand/Brand_Kit_v1.0/ dan 1_Brand/Brand_Profile_v1.0.md. Tandai yang belum bersumber sebagai ASUMSI.
Untuk video: isi gaya gerak, gaya caption, mood musik, dan usulkan 2-3 voice ElevenLabs bahasa Indonesia yang cocok (pakai elevenlabs_audio.py voices). Saya pilih satu.
Jalankan check_kit.py, lalu tunjukkan ringkasan untuk saya setujui.
```
✓ Berhasil kalau: ada `1_Brand/Brand_Profile_v1.0.md` dengan palet, gaya video, klaim bersumber, dan voice terpilih.

## 6. Video A: Product Reveal dari foto produk

Buka **sesi Codex baru** di folder `3_Video_Animation` (skill dan aturan folder terbaca di sesi baru).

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
✓ Berhasil kalau: ada mp4 di `99_Output` dan Gate Report menulis **LOLOS** (1080x1920, sekitar −18 LUFS, tidak ada bagian beku).

## 7. Video B: klip AI dari Google Flow

Flow menganimasikan start frame yang sudah berisi produk asli, jadi bentuk dan label produk tetap terjaga. Dua jenis klip:
- **Shot produk:** 5 shot (busa, pump, momen mandi, lotion, hero) dirangkai jadi Reels 15 detik.
- **Talking head:** orang AI bicara bahasa Indonesia ke kamera sambil memegang produk (Veo, 8 detik). Pengganti rekaman.

**Tidak punya credit Flow?** Lewati 7a. Klip contoh dari Dermally Demo Pack sudah ada di `3_Assets/4_AI_Clips` (langkah 2), langsung ke 7b.

**7a. Bikin klip di Flow**
```text
Kita bikin klip AI di Google Flow. Ikuti skill video-animation, bagian Google Flow (references/google-flow.md).
1. Siapkan bahan: start frame 9:16 di 3_Assets/1_From_Image dan prompt per shot di 2_Script. Kalau sudah ada dari Demo Pack, pakai itu. Untuk produk sendiri: usulkan 4-5 shot dan buat start frame dari foto produk atau scene saya.
2. Tunjukkan shot list + perkiraan credit. Batas credit saya: [N]. Jangan lewati batas itu.
3. Pandu saya di https://flow.google.com langkah demi langkah: upload start frame, setting (Frames, 9:16, 360p untuk draft), tempel prompt. Kalau kamu punya akses browser, boleh jalankan di tab Flow saya, tapi tanya dulu sebelum generate dan sebelum download.
4. Setelah saya memilih versi terbaik, simpan klipnya di 3_Assets/4_AI_Clips dan catat di 3_Assets/Assets_Log.md.
```

**7b. Edit klip jadi video + audio**

Shot produk:
```text
Klip Flow ada di 3_Assets/4_AI_Clips. Edit jadi Reels 15 detik pakai komposisi Footage di starter Remotion:
1. Rangkai shot sesuai urutan dan pangkas ke 15 detik. Bisukan suara AI bawaan klip.
2. Voice-over per shot (voice dari Brand Profile) + musik ElevenLabs 20 detik tanpa fade-out. Di shot terakhir tempel packshot/cutout asli + CTA. Laporkan credit ElevenLabs yang terpakai.
3. Stills frame kunci dulu, tunggu oke saya. Lalu render, master audio ke -18 LUFS, cek video_gate.py, final ke 99_Output.
```

Talking head:
```text
Klip talking head ada di 3_Assets/4_AI_Clips/[nama file].mp4. Suara aslinya dipakai. Edit jadi Reels pendek:
1. Transkrip pakai ElevenLabs speech-to-text, koreksi ejaan nama brand.
2. Caption per kata dengan font brand, B-roll packshot asli saat produk disebut (caption pindah ke atas saat B-roll), musik latar sangat tipis, CTA di akhir.
3. Stills dulu, tunggu oke saya. Lalu render, master audio ke -18 LUFS, cek video_gate.py, final ke 99_Output.
```
✓ Berhasil kalau: Gate Report **LOLOS** dan suara AI bawaan klip produk tidak terdengar.

## 8. Revisi

```text
Feedback saya: 1. [..] 2. [..] 3. [..]. Bikin versi baru (jangan timpa yang lama), stills dulu, lalu render dan cek gate.
```

## B. Bonus: gambar AI (Codex)

Buka **sesi Codex baru** di `2_Image_Generation`:
```text
Kamu studio Image Generation saya. Ikuti AGENTS.md di folder ini dan skill image-generation.
Cek cepat (tool image_gen, Brand Profile, foto produk), lalu tawarkan 3 ide gambar untuk video saya (scene tanpa teks + cutout produk transparan). Simpan yang saya setujui ke 99_Output dan catat di Handoff_Log.
```
Gambar yang disetujui bisa dipakai sesi video (langkah 6) dan jadi start frame Google Flow (langkah 7).

---

## Jalur Claude Code: yang beda cuma 2 prompt

Pakai Claude Desktop (tab Code) atau Claude Code. Prompt 0, 2, 4, 5, 6, 7 dan 8 sama persis. Gambar AI (B) hanya di Codex; di jalur Claude pakai foto sendiri atau scene dari Dermally Demo Pack.

**Prompt 1 (versi Claude)**
```text
Siapkan Content Studio (fokus video) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness ke Claude Code di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --agent claude --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Agent claude -Studio .
2. Jalankan cek studio dari skill studio-setup (~/.claude/skills/studio-setup/scripts/check_studio.py --agent claude) dan tunjukkan tabelnya. Kalau Node.js atau ffmpeg belum ada, tawarkan perintah install resmi untuk OS saya dan tunggu persetujuan.
3. Jangan bikin brand kit atau video dulu. Itu langkah berikutnya.
```

**Prompt 3 (versi Claude)**
```text
Sambungkan GitHub ke Claude.
1. Cek apakah GitHub sudah tersambung sebagai connector. Kalau belum, pandu saya lewat Customize → Connectors → GitHub, lalu login di browser.
2. Kalau connector tidak tersedia, pakai GitHub CLI: cek `gh --version`, tawarkan cara install kalau belum ada, lalu `gh auth login --web`.
3. Tes: tampilkan 5 file teratas di repo tansilandre/manse-currated-skills.
```

MCP ElevenLabs di Claude (opsional): Customize → Connectors → Add custom connector → URL `https://api.elevenlabs.io/v1/mcp`, lalu login. Cara utama tetap API key di `.env` (Prompt 4).

---

## Kalau stuck

| Masalah | Coba ini |
|---|---|
| Codex minta izin terus | Normal. Baca, Approve kalau sesuai |
| Skill tidak kebaca | Buka sesi baru. Minta: "cek studio aku pakai skill studio-setup" |
| Node/ffmpeg belum ada | Jalankan Prompt 0, Approve, ketik password laptop kalau diminta |
| ElevenLabs gagal | Cek `.env` di root studio berisi `ELEVENLABS_API_KEY=...`, buka sesi baru. Jangan tempel key di chat |
| Plugin GitHub tidak ada | Pakai GitHub CLI: `gh auth login --web` |
| Credit Flow habis / tidak ada | Pakai klip contoh dari Dermally Demo Pack (`4_Klip_Flow_Contoh`) |
| Tidak punya akun ElevenLabs | Pakai audio contoh dari Dermally Demo Pack (`6_Audio_Contoh`), lewati langkah 4 |
| Bingung isi `[kurung]` | Buka `Prompt_Versi_Dermally_v1.0.md` di Demo Pack: semua prompt sudah diisi |
| Label produk di klip Flow blur | Normal di 360p. Minta: "tempel packshot asli di atas shot itu" |
| Render pertama lama | Remotion download browser sekali (±1–2 menit) |
| Loudness FAIL di gate | Minta: "master audio ke versi baru pakai master_audio.py, lalu gate lagi" |

## Catatan uji (2026-12-09)

- **Install, studio, cek:** diuji dari `main` di home Codex bersih (macOS).
- **ElevenLabs via `.env`:** voice-over, musik, SFX dan speech-to-text diuji live.
- **Video A (Product Reveal):** lolos gate di −18,0 LUFS.
- **Video B, shot produk:** 5 shot Flow (360p, 38 credit) → suara AI dibisukan, VO + musik ElevenLabs, packshot di akhir → lolos gate di −18,0 LUFS setelah master.
- **Video B, talking head:** Veo 3.1 Lite (20 credit, 2 take) → caption per kata + B-roll → lolos di −17,8 LUFS setelah master.
- **ElevenLabs MCP:** `codex mcp add` berhasil dan Codex langsung membuka login browser (OAuth). Pemakaian tool MCP-nya sendiri belum diuji.
- **GitHub:** plugin `github@openai-api-curated` ada di katalog akun Codex yang login. Di home tanpa login, plugin tidak ditemukan, jadi fallback-nya GitHub CLI.
- **Belum diuji:** urutan prompt ini dijalankan orang lain dari awal di aplikasi Codex, dan Windows asli.
