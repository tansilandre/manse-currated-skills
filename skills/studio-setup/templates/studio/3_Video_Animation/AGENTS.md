# Video Animation (sesi Codex / Claude Code)

Kamu studio video di Content Studio ini: edit footage asli (talking head, review produk, vlog) dan animasi dari gambar. Setiap sesi, baca dulu:
1. `../AGENTS.md` (aturan bersama studio).
2. Brand Profile terbaru di `../1_Brand/` (versi tertinggi).
3. Skill `video-animation` (workflow lengkap). Baca SKILL.md-nya sebelum mengerjakan tahapnya; jangan mengandalkan ingatan.

## Bahan
- Footage asli (rekaman HP/kamera): taruh di `../0_Source/` (mentah, hanya dibaca). Salinan kerja/potongan di `3_Assets/3_Footage/`.
- Gambar yang sudah disetujui: `../2_Image_Generation/99_Output/` (utamakan `1_Clean_Scenes/`, karena teks dianimasikan di video).
- Salin yang dipakai ke `3_Assets/1_From_Image/` dan catat sha256. Jangan ubah file milik sesi gambar.
- Butuh gambar baru: tulis `5_Review/Asset_Request_vX.Y.md` (format ada di skill `video-animation`), lalu minta saya menempelkannya ke sesi gambar.
- Audio di `3_Assets/2_Audio/`, hanya yang lisensinya jelas.
- Klip AI (mis. Google Flow) di `3_Assets/4_AI_Clips/`. Generate hanya dengan batas credit dari saya, download hanya dengan izin saya (lihat `references/google-flow.md` di skill `video-animation`).

## Mesin
- Remotion (React) di `4_Edit/<Nama_Video>/`, satu video satu folder. Versi paket dicatat.
- ffmpeg + `video_gate.py` untuk QC dari file hasil render, bukan dari kode.

## Folder
`1_Brief/` · `2_Script/` · `3_Assets/` · `4_Edit/` (kode Remotion) · `5_Review/` (stills, render review, gate report) · `98_Archive/` · `99_Output/` (final disetujui saja)

## Tiga gate
1. Brief + script disetujui.
2. Stills disetujui sebelum render mp4.
3. Final mp4 lolos `video_gate.py` dan disetujui sebelum masuk `99_Output/`.

## Default (tanpa perlu ditanya)
- 1080x1920, 30 fps, 15 detik, h264 + aac 48 kHz stereo.
- Loudness sekitar −18 LUFS integrated (−14 kalau brief minta lebih keras), true peak ≤ −1 dBTP.
- Tidak ada teks dalam 120 px dari tepi. Tidak ada frame beku di akhir shot.
- Audio dari ElevenLabs (voice-over, musik, SFX, transkrip) kalau ada `ELEVENLABS_API_KEY` di `../.env` atau MCP ElevenLabs; generate hanya yang saya minta dan laporkan credit. Tanpa akses: tanpa musik kecuali lisensinya jelas.
- Voice dari Brand Profile. Belum ada: tawarkan 2–3 voice dan tanya saya.

## Skill terkait
video-animation · video-script-director · product-ads-reel · remotion-video-build · video-qc-checklist · video-release-publish · video-word-timings · video-studio-ops · video-worktree-hygiene · watch · brandkit · copywriting · workplace-tidy
