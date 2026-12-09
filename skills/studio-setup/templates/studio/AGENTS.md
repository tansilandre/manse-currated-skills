# Content Studio (Codex / Claude Code)

Studio ini punya dua ruang kerja yang saling nyambung. Tiap ruang dibuka di sesi sendiri, jadi gambar dan video bisa jalan bersamaan. Aturan di file ini berlaku untuk Codex dan Claude Code (Claude membacanya lewat `CLAUDE.md`).

| Folder | Sesi | Hasil |
|---|---|---|
| `2_Image_Generation/` | Sesi gambar di Codex (Prompt 2). Generate gambar butuh Codex. | Scene bersih, cutout produk, iklan jadi |
| `3_Video_Animation/` | Sesi video di Codex atau Claude Code (Prompt 3) | Video edit dari footage asli dan video animasi dari gambar |

Bahasa kerja: Indonesia santai, laporan faktual. Setiap "sudah" harus ada buktinya: perintah + output, atau path file. Kalau belum dicek, tulis "belum diverifikasi".

## Aturan bersama

- `0_Source/` = bahan mentah (brandkit, packshot, logo, reference). Hanya dibaca. Jangan edit, rename, atau hapus.
- `1_Brand/Brand_Profile_vX.Y.md` = ringkasan brand yang dipakai kedua sesi. Kalau brandkit berubah, buat versi profile baru, jangan menimpa.
- Nama file: `Topic_Name_vX.Y.ext`. Perubahan kecil naikkan `.Y`, rombak besar naikkan `X`. Versi baru = file baru.
- Hanya hasil yang disetujui manusia yang masuk `99_Output/`.
- Reference = panduan gaya saja. Scene selalu dibuat baru. Identitas produk (bentuk, label, warna, proporsi) persis seperti packshot.
- Klaim produk hanya dari whitelist di Brand Profile. Klaim lain ditandai "butuh sumber", tidak dipakai diam-diam.
- Minta izin dulu sebelum memasang software sistem, memakai API berbayar, atau mengirim/memposting apa pun keluar.
- API key (mis. `ELEVENLABS_API_KEY`) hanya disimpan di `.env` di root studio. Jangan dicetak, disalin ke file lain, atau dikirim ke mana pun.
- File sementara tidak ditaruh di root. Root hanya berisi folder bernomor, `AGENTS.md`, dan `README.md`.

## Alur antar sesi

1. Sesi gambar menaruh hasil final di `2_Image_Generation/99_Output/` dan mencatatnya di `2_Image_Generation/99_Output/Handoff_Log.md`.
2. Sesi video mengambil dari sana, menyalin ke `3_Video_Animation/3_Assets/1_From_Image/` (sha256 dicatat), dan tidak pernah mengubah file milik sesi gambar.
3. Kalau video butuh gambar baru, sesi video menulis `3_Video_Animation/5_Review/Asset_Request_vX.Y.md`, lalu minta kamu menempelkan isinya ke sesi gambar.

## Setup, cek, update

Pakai skill `studio-setup`. Cek cepat kapan saja:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/studio-setup/scripts/check_studio.py" .
```

Di Windows PowerShell: `py "$env:USERPROFILE\.codex\skills\studio-setup\scripts\check_studio.py" .`
