---
name: studio-setup
description: "Harness Content Studio untuk Codex dan Claude Code: bangun folder studio (Image Generation + Video Animation), cek alat/login/skill/brandkit dengan check_studio.py, buat Brand Profile dari brandkit, dan update/perbaiki/uninstall skill dari repo manse-currated-skills. Pakai saat setup studio pertama kali (Prompt 1), saat user bilang cek studio, studio rusak, update skill, pasang di PC lain, buat brand profile, atau brandkit baru masuk."
metadata:
  version: 2.0.0
  repo: https://github.com/tansilandre/manse-currated-skills
---

# Studio Setup (harness)

Skill ini menyiapkan dan merawat **Content Studio**: satu folder dengan dua ruang kerja Codex yang saling nyambung, gambar dan video. Detail kerja gambar ada di skill `image-generation`, detail video di skill `video-animation`.

Bahasa ke user: Indonesia santai. Setiap klaim "siap" harus dibuktikan dengan output perintah.

## Struktur studio

```
<Studio>/
├── AGENTS.md                 aturan bersama (dibaca sesi root)
├── README.md                 panduan singkat untuk manusia
├── 0_Source/                 brandkit, packshot, logo, reference (mentah, hanya dibaca)
├── 1_Brand/                  Brand_Profile_vX.Y.md (dipakai kedua sesi)
├── 2_Image_Generation/       sesi Codex gambar (Prompt 2) + AGENTS.md sendiri
│   └── 1_Brief 2_Prompt 3_Generate 4_Review 98_Archive 99_Output/{1_Clean_Scenes,2_Finished_Ads}
└── 3_Video_Animation/        sesi Codex video (Prompt 3) + AGENTS.md sendiri
    └── 1_Brief 2_Script 3_Assets/{1_From_Image,2_Audio} 4_Edit 5_Review 98_Archive 99_Output
```

Template lengkapnya ada di `templates/studio/` di folder skill ini. Brand Profile memakai `templates/Brand_Profile_Template.md`.

Kenapa dua sesi: tiap sesi Codex hanya boleh menulis di foldernya sendiri (sandbox), jadi gambar dan video tidak saling tabrak. Sesi video hanya **membaca** `../2_Image_Generation/99_Output/` lalu menyalin ke folder miliknya.

## Setup pertama (Prompt 1)

Jalankan berurutan dan tunjukkan output tiap langkah.

1. **Pasang skill + bangun studio.** Kalau installer belum dijalankan, jalankan dari folder studio (perlu jaringan; minta izin/escalation kalau sandbox menolak):
   - macOS / Linux: `curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .`
   - Windows PowerShell: `$s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .`

   Sedang berjalan di **Claude Code**? Tambahkan `--agent claude` (Windows: `-Agent claude`) supaya skill masuk ke `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`). Punya dua-duanya: `--agent both`.

   Installer tidak pernah menimpa file studio yang sudah ada, dan membackup skill lama ke `skills-backup/<waktu>/` di sebelah folder skill.

   Kalau installer tidak bisa dijalankan, bangun manual: salin isi `templates/studio/` ke folder studio **tanpa menimpa** file yang sudah ada.

2. **Cek studio.**
   ```bash
   python3 "${CODEX_HOME:-$HOME/.codex}/skills/studio-setup/scripts/check_studio.py" .
   ```
   Windows: `py "$env:USERPROFILE\.codex\skills\studio-setup\scripts\check_studio.py" .`
   Dipasang sebagai plugin? Script yang sama ada di `~/.codex/plugins/cache/manse-currated-skills/content-studio/<versi>/skills/studio-setup/scripts/`.
   Kalau Python tidak ada, cek manual: `git --version`, `node --version` (≥ 18), `npm --version`, `ffmpeg -version`, `ffprobe -version`, `codex login status`, lalu pastikan tiap skill di `bundles.txt` repo punya `SKILL.md` di `~/.codex/skills/<nama>/`.

3. **Alat yang kurang.** Sebutkan apa yang kurang dan untuk apa (gambar butuh login Codex saja; video butuh Node ≥ 18, npm, ffmpeg, ffprobe). Tawarkan perintah resmi sesuai OS (mis. `brew install node ffmpeg`, `winget install OpenJS.NodeJS.LTS Gyan.FFmpeg`, `sudo apt install nodejs npm ffmpeg`). **Jangan memasang tanpa persetujuan user.**

4. **Login.** Tool `image_gen` butuh login dengan akun ChatGPT (bukan API key). `codex login status` bisa bilang `Not logged in` walaupun aplikasi Codex sudah login (aplikasi bisa menyimpan login terpisah dari CLI). Ujian yang sebenarnya: apakah tool `image_gen` terlihat di sesi ini. Kalau tidak terlihat, minta user menjalankan `codex login` (atau login ulang di aplikasi Codex dengan akun ChatGPT), lalu buka sesi baru. Jangan pernah meminta atau mengetik password.

5. **Brand.** Lihat bagian Brand Profile di bawah.

6. **Laporan akhir** (format di bawah), lalu beri tahu user langkah berikutnya: buka sesi Codex baru di `2_Image_Generation/` → Prompt 2, dan di `3_Video_Animation/` → Prompt 3. Skill baru terbaca di sesi baru.

## Brand Profile

Brand Profile adalah ringkasan satu halaman yang membuat sesi gambar dan video konsisten: `1_Brand/Brand_Profile_vX.Y.md`, dari `templates/Brand_Profile_Template.md`.

Susun lewat skill **`brand-kit-builder`**: skill itu membangun (atau merapikan) brand kit lengkap di `1_Brand/Brand_Kit_vX.Y/` (panduan, image generation, video, copywriting, token warna/font, salinan aset), menjalankan QC, lalu menulis Brand Profile dari kit itu.

- **Brandkit ada di `0_Source/`:** kit lama dirapikan ke struktur yang sama. Setiap baris menyebut file sumbernya; klaim hanya yang tertulis di brandkit.
- **Brandkit belum ada:** beri tiga pilihan, dengan default yang paling cepat:
  1. (default) User menaruh file brand apa adanya di `0_Source/` (logo, foto produk, PDF panduan), lalu warna dan identitas produk diekstrak dari file itu.
  2. User memberi link website/Instagram; warna, font, dan logo dibaca dari halaman publik. Baris tanpa sumber ditandai `ASUMSI`.
  3. Belum punya apa-apa (atau latihan "Demo Brand"): wawancara singkat maksimal 6 pertanyaan berjawaban default, hasilnya starter kit bertanda `ASUMSI`.
- Skill `brand-kit-builder` belum terpasang? Isi template langsung dari bahan di `0_Source/` dengan aturan yang sama.
- Profile adalah draft sampai user setuju. Perubahan = versi baru (`v1.1`), tidak menimpa.

## Cek, update, perbaiki, uninstall

| Mau apa | Perintah |
|---|---|
| Cek studio | `python3 "${CODEX_HOME:-$HOME/.codex}/skills/studio-setup/scripts/check_studio.py" .` |
| Update semua skill | jalankan lagi installer (perintah di langkah 1, tanpa `--studio` juga boleh) |
| Pasang sebagian | tambah `--only image` / `--only video` / `--only image,video,research` (Windows: `-Only image`) |
| Uninstall skill repo ini | `... | bash -s -- --uninstall` (Windows: `-Uninstall`). Hanya menghapus skill yang tercatat di manifest; folder studio tidak disentuh. |
| Pasang di PC lain | jalankan installer yang sama di PC itu, lalu Prompt 1 di folder studionya |

Manifest instalasi: `$CODEX_HOME/skills/.manse-currated-skills.json` (repo, ref, commit, waktu, daftar skill).

## Format laporan setup

```
## Setup Content Studio
| Cek | Status | Bukti |
|---|---|---|
| Skill (core/image/video) | OK 20/20 | check_studio.py |
| Login Codex | OK / BELUM | `codex login status` |
| Node / npm / ffmpeg | OK v22 / … | versi |
| Folder studio | OK | tree 2 level |
| Brandkit | 4 panduan, 2 packshot | path |
| Brand Profile | 1_Brand/Brand_Profile_v1.0.md (draft) | path |

Sesi gambar: SIAP / BELUM SIAP (alasan)
Sesi video: SIAP / BELUM SIAP (alasan)

Langkah kamu berikutnya:
1. …
```

## Aturan

- `0_Source/` hanya dibaca. Jangan edit, rename, hapus.
- Jangan menimpa file yang sudah ada. Versi baru = file baru.
- Jangan membuat gambar atau video di tahap setup.
- Minta izin sebelum memasang software sistem atau memakai API berbayar.
- Jangan menyimpan atau menampilkan API key/token di file studio.
