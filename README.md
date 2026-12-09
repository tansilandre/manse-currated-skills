# manse-currated-skills

Skill kurasi + harness untuk **Codex (ChatGPT)** dan **Claude Code**: studio **Image Generation** dan **Video** yang saling nyambung. Sekali pasang, bisa dipakai di komputer siapa saja (macOS, Windows, Linux).

- Gambar dibuat dengan tool bawaan Codex `image_gen` (cukup login ChatGPT, tanpa API key).
- Video: edit footage asli (potong jeda, caption per kata, B-roll) dan animasi dari gambar dengan Remotion, di Codex **atau** Claude Code.
- Setiap hasil dicek dengan angka, bukan klaim: ukuran, transparansi, loudness, frame beku, sha256.

**Yang kamu butuhkan:** langganan ChatGPT (untuk Codex) **atau** Claude (untuk Claude Code). Gambar AI hanya ada di Codex; pengguna Claude tetap bisa edit video dari footage dan foto sendiri. Untuk video: Node.js 18+ dan ffmpeg (Codex/Claude bisa bantu memasang setelah kamu setuju).

## Mulai dalam 3 prompt

> **Workshop / langkah lengkap di Codex (fokus video):** persiapan akun + tools → install → produk (punya sendiri atau demo Dermally) → GitHub → ElevenLabs → brand kit → video + audio (termasuk klip AI Google Flow), semua prompt berurutan ada di [docs/CODEX_STEP_BY_STEP.md](docs/CODEX_STEP_BY_STEP.md).

| Langkah | Buka Codex di folder | Tempel | Hasil |
|---|---|---|---|
| 1. Setup (sekali) | folder kosong, mis. `Documents/My_Studio` | Prompt 1 (versi Codex atau Claude) | Skill terpasang, studio jadi, Brand Profile dibuat |
| 2. Gambar (Codex) | `My_Studio/2_Image_Generation` | Prompt 2 | 3 ide gambar dari brand kamu, siap digenerate |
| 3. Video (Codex/Claude) | `My_Studio/3_Video_Animation` | Prompt 3 | 3 ide video dari footage dan gambar yang ada |

Langkah 2 dan 3 dibuka di **sesi baru** masing-masing, dan boleh jalan bersamaan. Punya brandkit, logo, atau foto produk? Taruh di `My_Studio/0_Source/` sebelum atau sesudah Prompt 1.

### Prompt 1 — Setup studio

Buka Codex di folder studio kamu (boleh kosong), lalu tempel:

```text
Siapkan Content Studio (Image Generation + Video Animation) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness ke Codex di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin akses internet kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .
2. Lalu buka skill studio-setup yang baru terpasang (~/.codex/skills/studio-setup/SKILL.md) dan ikuti bagian "Setup pertama" sampai selesai, termasuk Brand Profile dari brandkit di 0_Source/. Kalau 0_Source/ kosong, tawarkan pilihannya ke saya.
3. Tutup dengan tabel singkat: apa yang sudah siap, apa yang kurang, dan langkah saya berikutnya.

Jangan bikin gambar atau video dulu. Tanya saya sebelum memasang software lain.
```

### Prompt 1 versi Claude Code

Pakai Claude, bukan Codex? Buka Claude Code (aplikasi Claude tab Code, atau `claude` di terminal) di folder studio, lalu tempel:

```text
Siapkan Content Studio (video editing + animasi) di folder ini, pakai repo https://github.com/tansilandre/manse-currated-skills.

1. Pasang skill + harness untuk Claude Code di komputer ini dan bangun studio di folder ini dengan installer resmi. Pilih perintah sesuai OS saya, dan minta izin kalau perlu:
   - macOS / Linux: curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --agent claude --studio .
   - Windows: $s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Agent claude -Studio .
2. Lalu buka skill studio-setup yang baru terpasang (folder skills Claude, biasanya ~/.claude/skills/studio-setup/SKILL.md) dan ikuti bagian "Setup pertama" sampai selesai, termasuk Brand Profile dari brandkit di 0_Source/. Kalau 0_Source/ kosong, tawarkan pilihannya ke saya.
3. Tutup dengan tabel singkat: apa yang sudah siap, apa yang kurang, dan langkah saya berikutnya.

Jangan bikin video dulu. Tanya saya sebelum memasang software lain.
```

### Prompt 2 — Image Generation (Codex)

Buka **sesi Codex baru** di `My_Studio/2_Image_Generation`, lalu tempel:

```text
Kamu studio Image Generation saya. Ikuti AGENTS.md di folder ini dan skill image-generation.

Mulai dengan cek cepat (tool image_gen, Brand Profile, packshot produk), lalu tawarkan 3 ide gambar pertama yang cocok untuk brand saya dan tanya mana yang mau dibuat duluan.
```

### Prompt 3 — Video (Codex atau Claude Code)

Buka **sesi baru** di `My_Studio/3_Video_Animation` (Codex atau Claude Code), lalu tempel:

```text
Kamu studio video saya. Ikuti AGENTS.md di folder ini dan skill video-animation.

Mulai dengan cek cepat (node, ffmpeg, footage di ../0_Source, gambar siap pakai di ../2_Image_Generation/99_Output), lalu tawarkan 3 ide video pendek dari bahan yang ada dan tanya mana yang mau dibuat duluan. Kalau bahannya belum cukup, bilang apa yang masih kurang (foto produk, klip Google Flow) atau buatkan Asset Request untuk sesi gambar.
```

Setelah itu cukup ngobrol biasa: *"buat 3 foto produk untuk feed"*, *"bikin cutout transparan botolnya"*, *"edit klip Google Flow ini jadi reels 15 detik pakai voice-over"*, *"animasikan Hero_v1.0 jadi reels 15 detik"*.

Teks prompt yang sama ada di [`prompts/`](prompts/) kalau mau disalin dari file.

## Cara kerjanya

```mermaid
flowchart LR
  S["0_Source<br/>brandkit, packshot, logo"] --> B["1_Brand<br/>Brand Profile"]
  B --> I["Sesi gambar<br/>2_Image_Generation"]
  B --> V["Sesi video<br/>3_Video_Animation"]
  I -- "99_Output + Handoff_Log" --> V
  V -- "Asset_Request (kamu tempel)" --> I
```

| | Image Generation | Video Animation |
|---|---|---|
| Gate 1 | Brief + prompt disetujui | Brief + script/shot list disetujui |
| Gate 2 | Hasil di-QC (`image_qc.py` + mata), kamu pilih | Stills disetujui sebelum render mp4 |
| Gate 3 | Final masuk `99_Output/` + Handoff_Log | Render lolos `video_gate.py`, final masuk `99_Output/` |

Kenapa dua sesi: tiap sesi (Codex atau Claude Code) hanya menulis di foldernya sendiri, jadi gambar dan video tidak saling tabrak. Sesi video hanya *membaca* hasil sesi gambar lalu menyalin ke foldernya. Detail lengkap: [docs/WORKFLOW.md](docs/WORKFLOW.md).

### Struktur studio

```
My_Studio/
├── AGENTS.md · README.md
├── 0_Source/              brandkit, packshot, logo, reference (hanya dibaca)
├── 1_Brand/               Brand_Profile_vX.Y.md, dipakai kedua sesi
├── 2_Image_Generation/    1_Brief 2_Prompt 3_Generate 4_Review 98_Archive
│   └── 99_Output/         1_Clean_Scenes (tanpa teks, untuk video) · 2_Finished_Ads
└── 3_Video_Animation/     1_Brief 2_Script 3_Assets 4_Edit 5_Review 98_Archive 99_Output
```

## Fitur

**Image Generation**
- Brief → prompt art-direction → `image_gen` → QC → final, dengan 3 varian beda konsep per brief.
- Mode: scene baru, produk persis dari packshot, gaya dari reference (tanpa menyalin), edit, iklan jadi dengan copy.
- Bahan video: scene bersih tanpa teks, cutout produk transparan, plate latar untuk parallax, detail shot.
- `image_qc.py`: ukuran, aspek, alpha + persentase transparan, ukuran file, sha256, baris Handoff_Log.

**Video (Codex atau Claude Code)**
- Edit footage asli: potong jeda dan salah ucap, caption per kata yang sinkron, B-roll dari sesi gambar, crop otomatis ke 9:16.
- 8 format siap pakai: Talking Head Recut, Review Produk, Product Reveal, Ken Burns Story, Parallax Pop, Ads to Reel, Texture Loop, AI Shot Reel (Google Flow).
- Audio dari ElevenLabs (API key di `.env` atau MCP): voice-over per shot dengan timing kata, musik latar dengan ducking otomatis, SFX, transkrip footage untuk caption, lalu `master_audio.py` ke −18 LUFS.
- Klip AI dari Google Flow: start frame 9:16 berisi produk asli, draft 360p hemat credit, QC label, upscale 720p per klip, lalu dirangkai di Remotion. Selalu dengan batas credit dari user.
- Starter Remotion yang sudah diuji render (1080×1920, 30 fps): Ken Burns, cutout melayang dengan bayangan, teks per kata di safe zone, crossfade; render tidak pernah menimpa file lama.
- `video_gate.py`: ukuran, fps, durasi, codec, pix_fmt, audio, loudness LUFS + true peak, frame hitam, bagian beku, gerak MAD@5fps, ekor beku, sha256 → Gate Report Markdown.
- Asset Request: video minta gambar baru ke sesi gambar dengan format yang jelas.

**Harness**
- Installer satu baris untuk macOS/Linux/WSL (`install.sh`) dan Windows (`install.ps1`), juga bisa sebagai plugin Codex.
- Bangun studio tanpa menimpa file yang sudah ada; skill lama otomatis dibackup ke `~/.codex/skills-backup/`.
- `check_studio.py`: cek alat, login, skill, folder, brandkit, Brand Profile, lalu bilang langkah berikutnya.
- Brand kit: `brand-kit-builder` bikin kit lengkap dari logo/website/foto atau dari nol, lalu Brand Profile satu halaman (palet, STYLE BLOCK, identitas produk, whitelist klaim) supaya gambar dan video konsisten.

## Pasang, update, uninstall

Prompt 1 sudah menjalankan installer. Kalau mau manual:

```bash
# macOS / Linux / WSL: pasang semua skill + bangun studio di folder sekarang
curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .
```

```powershell
# Windows PowerShell
$s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .
```

| Mau apa | macOS / Linux | Windows |
|---|---|---|
| Pasang untuk Claude Code | `... \| bash -s -- --agent claude` (`both` untuk dua-duanya) | `... -Agent claude` |
| Update ke versi terbaru | jalankan perintah yang sama (tanpa `--studio` juga boleh) | sama |
| Pasang sebagian | `... \| bash -s -- --only image` (`image`, `video`, `research`) | `... -Only image` |
| Lihat daftar skill | `... \| bash -s -- --list` | `... -List` |
| Uninstall | `... \| bash -s -- --uninstall` | `... -Uninstall` |

Sebagai plugin Codex, salin dari clone, opsi lain, dan masalah umum: [docs/INSTALL.md](docs/INSTALL.md).

Skill dibaca Codex di sesi **baru**. Setelah pasang/update, buka sesi baru.

## Katalog skill

| Skill | Workflow | Isi | Sumber | Lisensi |
|---|---|---|---|---|
| `studio-setup` | Harness | Bangun & cek studio, Brand Profile, update/uninstall | Buatan sendiri | MIT |
| `image-generation` | Image | Workflow gambar Codex: brief → prompt → `image_gen` → QC → serah-terima ke video | Buatan sendiri | MIT |
| `image-editing` | Image | Iklan jadi dalam satu output model: copy persis di prompt, klaim dari whitelist, retry-pilih-terbaik, QC gate | Buatan sendiri | MIT |
| `visual-reference-sourcing` | Image | Cari reference di luar Pinterest, keyword tajam anti AI-slop, QC gate wajib per reference | Buatan sendiri | MIT |
| `generate-prompt-image-codex` | Image (cadangan) | Ubah ide/brief jadi prompt `gpt-image-2` + settings, atau varian | Buatan sendiri | MIT |
| `generate-actual-image-codex` | Image (cadangan) | Panggil Images API OpenAI-compatible dengan API key sendiri, simpan + verifikasi file | Buatan sendiri | MIT |
| `video-animation` | Video | Workflow video: edit footage (potong, caption per kata, B-roll), animasi gambar, klip AI Google Flow, audio ElevenLabs (voice-over, musik, SFX, transkrip) → Remotion → stills → render → `video_gate.py` + mastering → final | Buatan sendiri | MIT |
| `video-script-director` | Video | Cek fakta primer → script tiga beat → storyboard hook 0–3 s → material list → teks per network | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-script/) (diekstrak) | MIT |
| `product-ads-reel` | Video | Iklan produk vertikal 15–30 s: hook 1,5 s, satu benefit, satu CTA, klaim dari whitelist brand | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-script/) (diadaptasi) | MIT |
| `remotion-video-build` | Video | Scene dari satu reference clip, aturan craft, daftar larangan, sound by event, cek stills | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-build/) (diekstrak) | MIT |
| `video-qc-checklist` | Video | Checklist QC satu halaman + cara memberi verdict dan memblokir hanya dengan bukti | [buildwithyerke.com](https://buildwithyerke.com/downloads/free-preview-paper-videos.txt) (diekstrak) | MIT |
| `video-release-publish` | Video | Cover dari render, master A/B, post text per network, lisensi musik, retro | [buildwithyerke.com](https://buildwithyerke.com/guides/paper-reels-review-release/) (diekstrak) | MIT |
| `video-word-timings` | Video | whisper.cpp → word list, koreksi nama, deteksi kata hilang/ganda, turunkan durasi shot | [buildwithyerke.com](https://buildwithyerke.com/downloads/free-preview-paper-videos.txt) (diekstrak) | MIT |
| `video-studio-ops` | Video | SOP studio video: tahap, tiga gate, jalur idea-to-publish, kontrak task, cap fix round, retro | [buildwithyerke.com](https://buildwithyerke.com/systems/video-studio/) (diekstrak) | MIT |
| `video-worktree-hygiene` | Video | Satu video = satu folder = satu branch = satu worktree; merge dan bersih-bersih setelah publish | [buildwithyerke.com](https://buildwithyerke.com/guides/parallel-workers-own-worktree/) (diekstrak) | MIT |
| `watch` | Video | Tonton video apa pun (URL/lokal): frame scene-aware, OCR, transkrip Whisper lokal, indeks untuk pertanyaan lanjutan | [oxbshw/watch-skill](https://github.com/oxbshw/watch-skill) | MIT |
| `brand-kit-builder` | Bersama | Bikin brand kit dari brandkit lama, logo/website/foto, atau dari nol (maks 6 pertanyaan): ekstrak warna & token, kit gambar/video/copy, Brand Profile, QC kontras + klaim bersumber | Buatan sendiri | MIT |
| `workplace-tidy` | Bersama | Struktur folder kerja rapi, versi lama tidak tertimpa | [tansilandre/workplace-tidy](https://github.com/tansilandre/workplace-tidy) | MIT |
| `brandkit` | Bersama | Brand-guidelines board, logo system, identity deck, template brand | [nexu-io/open-design](https://github.com/nexu-io/open-design/blob/main/skills/brandkit/SKILL.md) (diadaptasi) | Apache-2.0 |
| `copywriting` | Bersama | Copywriting hook Indonesia, riset dulu (voice of customer, kompetitor, angka bersumber), blacklist AI-tells | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/blob/main/skills/copywriting/SKILL.md) (diadaptasi) | MIT |
| `prior-artifact-recovery` | Bersama | Temukan file dan sesi Codex lama, verifikasi state, baru jalankan; tidak menimpa file lama | Buatan sendiri | MIT |
| `market-research` | Riset | TAM/SAM/SOM dua arah + rekonsiliasi, segmentasi, triangulasi demand, audit survei | [borghei/Claude-Skills](https://github.com/borghei/Claude-Skills/tree/main/research-ops/market-research) | MIT + Commons Clause |
| `product-research` | Riset | Discovery: pilih metode, screener, panduan wawancara, skor bukti jadi insight | [borghei/Claude-Skills](https://github.com/borghei/Claude-Skills/tree/main/research-ops/product-research) | MIT + Commons Clause |
| `synthetic-buyer-panel` | Riset | Panel pembeli simulasi: buy rate, objection, koridor harga (directional, bukan bukti demand nyata) | [borghei/Claude-Skills](https://github.com/borghei/Claude-Skills/tree/main/research-ops/synthetic-buyer-panel) | MIT + Commons Clause |

Bundle installer (`bundles.txt`): **core** (selalu ikut) = studio-setup, workplace-tidy, prior-artifact-recovery, brandkit, copywriting, brand-kit-builder · **image** · **video** · **research**.

## Masalah umum

| Gejala | Solusi |
|---|---|
| `image_gen` tidak muncul di sesi gambar | Login Codex dengan akun ChatGPT (`codex login` atau di aplikasi), update Codex, lalu buka sesi baru. Skill ini tidak diam-diam pindah ke API key. |
| Skill tidak terbaca | Buka sesi baru. Cek dengan `python3 ~/.codex/skills/studio-setup/scripts/check_studio.py .` (Claude: `~/.claude/skills/...`) |
| Codex minta izin jaringan/akses saat setup | Setujui: installer perlu internet dan menulis ke `~/.codex/skills`. |
| Windows: `python3` tidak dikenal | Pakai `py` (Python launcher), atau pasang Python dari python.org / `winget install Python.Python.3.12`. |
| Video: `node`/`ffmpeg` tidak ada | macOS `brew install node ffmpeg` · Windows `winget install OpenJS.NodeJS.LTS Gyan.FFmpeg` · Ubuntu `sudo apt install nodejs npm ffmpeg` |
| Mau pindah ke PC lain | Jalankan Prompt 1 di PC itu. Folder studio boleh disalin; skill dipasang ulang oleh installer. |

Lainnya: [docs/INSTALL.md](docs/INSTALL.md#masalah-umum).

## Catatan kurasi

- Semua `SKILL.md` lolos validator skill Codex (`quick_validate.py`): frontmatter hanya `name`, `description`, `license`, `allowed-tools`, `metadata`.
- Deskripsi `market-research`, `product-research`, `synthetic-buyer-panel` diterjemahkan ke Indonesia + kata pemicu; isi, references, scripts, dan assets tidak diubah dari upstream.
- `brandkit` dan `copywriting` adalah edisi adaptasi (output Indonesia, aturan riset dan brandkit, rendering lewat `image_gen`); provenance ada di dalam SKILL.md masing-masing.
- Hasil `synthetic-buyer-panel` selalu directional, bukan bukti demand nyata.
- Remotion gratis untuk individu dan tim kecil; perusahaan yang lebih besar butuh lisensi ([remotion.dev/license](https://www.remotion.dev/license)).
- Lisensi tiap skill ada di file `LICENSE` dalam foldernya. Commons Clause artinya boleh dipakai dan dibagikan bebas, tapi tidak boleh dijual sebagai produk berbayar.
