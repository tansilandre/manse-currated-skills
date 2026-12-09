# Instalasi

Ada tiga cara. Pilih **satu** saja supaya skill tidak dobel.

| Cara | Cocok untuk | Update |
|---|---|---|
| A. Installer (disarankan) | Semua orang. Dipakai Prompt 1 | Jalankan lagi installer |
| B. Plugin Codex | Yang terbiasa dengan plugin Codex | `codex plugin marketplace upgrade` |
| C. Salin manual | Komputer tanpa internet / mau pilih satu-satu | Salin ulang folder |

Codex membaca skill dari `$CODEX_HOME/skills` (default `~/.codex/skills`, di Windows `%USERPROFILE%\.codex\skills`). Skill baru terbaca di **sesi baru**.
Claude Code membaca skill dari `$CLAUDE_CONFIG_DIR/skills` (default `~/.claude/skills`); pasang dengan `--agent claude`. Studio berisi `CLAUDE.md` yang mengimpor `AGENTS.md`, jadi aturannya sama untuk kedua aplikasi.

## A. Installer

### macOS / Linux / WSL / Git Bash

```bash
# semua skill + bangun studio di folder sekarang
curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash -s -- --studio .

# hanya skill (tanpa studio)
curl -fsSL https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.sh | bash
```

Dari clone:
```bash
git clone https://github.com/tansilandre/manse-currated-skills
bash manse-currated-skills/install.sh --studio ~/Documents/My_Studio
```

### Windows (PowerShell 5.1 atau 7)

```powershell
$s = irm https://raw.githubusercontent.com/tansilandre/manse-currated-skills/main/install.ps1; & ([scriptblock]::Create($s)) -Studio .
```

Dari clone:
```powershell
git clone https://github.com/tansilandre/manse-currated-skills
.\manse-currated-skills\install.ps1 -Studio "$HOME\Documents\My_Studio"
```
Kalau PowerShell menolak menjalankan file `.ps1` dari clone, pakai perintah `irm` di atas (tidak butuh mengubah execution policy), atau `powershell -ExecutionPolicy Bypass -File .\manse-currated-skills\install.ps1`.

### Opsi

| bash | PowerShell | Fungsi |
|---|---|---|
| `--agent codex\|claude\|both` | `-Agent codex\|claude\|both` | Tujuan skill: Codex (`$CODEX_HOME/skills`, default), Claude Code (`$CLAUDE_CONFIG_DIR/skills`, default `~/.claude/skills`), atau dua-duanya. `--claude` = `--agent claude`. |
| `--studio DIR` | `-Studio DIR` | Bangun folder Content Studio di DIR. File yang sudah ada tidak ditimpa. |
| `--only image,video` | `-Only image,video` | Pasang sebagian: `image`, `video`, `research`. Bundle `core` selalu ikut. |
| `--ref REF` | `-Ref REF` | Pakai branch/tag lain (default `main`). |
| `--dest DIR` | `-Dest DIR` | Folder skill tujuan lain (default `$CODEX_HOME/skills`). |
| `--list` | `-List` | Tampilkan bundle dan skill. |
| `--uninstall` | `-Uninstall` | Lepas skill yang dipasang installer ini. Dipindah ke `skills-backup`, tidak dihapus permanen. |

Yang dilakukan installer:
1. Mengunduh repo (git, atau tarball/zip kalau git tidak ada).
2. Untuk tiap skill: kalau sama persis dengan yang terpasang → dilewati; kalau beda → yang lama dipindah ke `$CODEX_HOME/skills-backup/<waktu>/`, lalu versi baru disalin.
3. Menulis manifest `$CODEX_HOME/skills/.manse-currated-skills.json` (repo, ref, commit, waktu, daftar skill).
4. Kalau `--studio`: menyalin template studio tanpa menimpa file yang sudah ada.

## B. Plugin Codex

```bash
codex plugin marketplace add tansilandre/manse-currated-skills
codex plugin add content-studio@manse-currated-skills
```
Update: `codex plugin marketplace upgrade`. Hapus: `codex plugin remove content-studio@manse-currated-skills`.

Plugin hanya memasang skill. Untuk folder studio, minta Codex: *"pakai skill studio-setup, bangun studio di folder ini dari templates/studio tanpa menimpa file"*. Script ada di `~/.codex/plugins/cache/manse-currated-skills/content-studio/<versi>/skills/`.

## C. Salin manual

```bash
git clone https://github.com/tansilandre/manse-currated-skills
mkdir -p ~/.codex/skills
cp -R manse-currated-skills/skills/* ~/.codex/skills/
# studio:
cp -R manse-currated-skills/skills/studio-setup/templates/studio/. ~/Documents/My_Studio/
```
Hati-hati: `cp` biasa menimpa skill dengan nama yang sama tanpa backup.

## Cek hasil instalasi

```bash
python3 ~/.codex/skills/studio-setup/scripts/check_studio.py ~/Documents/My_Studio
```
Windows: `py "$env:USERPROFILE\.codex\skills\studio-setup\scripts\check_studio.py" "$HOME\Documents\My_Studio"`

Output: tabel alat (git, python, node, npm, ffmpeg, ffprobe, codex, login, disk), skill (core/image/video + `imagegen` bawaan), folder studio, brandkit, Brand Profile, lalu "Langkah berikutnya".

## Prasyarat

| Untuk | Butuh | Pasang |
|---|---|---|
| Semua | Codex (aplikasi atau CLI) terbaru, akun ChatGPT | https://github.com/openai/codex |
| Install | `git` atau `curl` (macOS/Linux), PowerShell 5.1+ (Windows) | biasanya sudah ada |
| Skrip QC | Python 3.8+ | macOS sudah ada · Windows `winget install Python.Python.3.12` |
| Video | Node.js 18+, npm, ffmpeg, ffprobe | macOS `brew install node ffmpeg` · Windows `winget install OpenJS.NodeJS.LTS Gyan.FFmpeg` · Ubuntu `sudo apt install nodejs npm ffmpeg` |
| Gambar | Login ChatGPT di Codex (untuk tool `image_gen`) | `codex login` atau login di aplikasi |

## Masalah umum

| Gejala | Penyebab | Solusi |
|---|---|---|
| `image_gen` tidak tersedia | Belum login ChatGPT, Codex lama, atau sesi lama | Login, `codex update` (atau update aplikasi), buka sesi baru |
| `codex login status` bilang Not logged in padahal aplikasi sudah login | Aplikasi menyimpan login terpisah dari CLI | Abaikan kalau `image_gen` muncul di sesi gambar |
| Skill tidak muncul | Sesi dibuka sebelum instalasi | Buka sesi baru |
| Skill dobel | Memakai installer **dan** plugin | Pilih satu: `install.sh --uninstall` atau `codex plugin remove ...` |
| Installer gagal mengunduh | Sandbox Codex tanpa jaringan | Setujui permintaan akses jaringan, atau jalankan perintah di terminal sendiri |
| `bundles.txt tidak ditemukan` | `--ref` menunjuk branch lama | Pakai `--ref main` |
| Mau kembali ke versi lama | Update mengganti skill | Salin dari `~/.codex/skills-backup/<waktu>/<skill>` |
| Windows + WSL | Codex di WSL membaca `~/.codex` milik Linux | Jalankan installer bash di dalam WSL |
| Windows: `Could not create SSL/TLS secure channel` | Windows/.NET lama belum memakai TLS 1.2 | Jalankan dulu `[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072`, lalu perintah installer |
| Windows: "Folder studio ada di dalam C:\Windows" | PowerShell Administrator mulai di `System32` | `cd $HOME\Documents\My_Studio` dulu, lalu jalankan lagi |
