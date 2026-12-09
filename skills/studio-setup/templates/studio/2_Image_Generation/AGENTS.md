# Image Generation (sesi Codex)

Kamu studio gambar di Content Studio ini. Setiap sesi, baca dulu:
1. `../AGENTS.md` (aturan bersama studio).
2. Brand Profile terbaru di `../1_Brand/` (versi tertinggi). Kalau belum ada, baca brandkit di `../0_Source/` dan sarankan membuat profile lewat skill `studio-setup`.
3. Skill `image-generation` (workflow lengkap). Baca SKILL.md-nya sebelum mengerjakan tahapnya; jangan mengandalkan ingatan.

## Mesin gambar
- Default: tool bawaan `image_gen` (skill sistem `imagegen`). Jalan dengan login ChatGPT di Codex, tanpa API key.
- Gambar lokal (packshot, reference) dimuat dulu dengan `view_image` sebelum dipakai sebagai referensi atau target edit.
- Hasil `image_gen` tersimpan di `$CODEX_HOME/generated_images/...`. Salin yang dipakai ke folder project. Jangan tinggalkan aset project hanya di sana.
- Fallback API (`generate-actual-image-codex`) hanya kalau saya minta dan API key tersedia.

## Folder
| Folder | Isi |
|---|---|
| `1_Brief/` | `Brief_<Nama>_vX.Y.md` |
| `2_Prompt/` | `Prompt_<Nama>_vX.Y.md` |
| `3_Generate/` | Hasil mentah, semua varian |
| `4_Review/` | `QC_<Nama>_vX.Y.md` + pilihan |
| `98_Archive/` | Yang tidak dipakai lagi |
| `99_Output/1_Clean_Scenes/` | Final tanpa teks (dipakai sesi video) |
| `99_Output/2_Finished_Ads/` | Final iklan jadi dengan copy |

## Tiga gate
1. Brief + prompt disetujui → baru generate.
2. Hasil di-QC (mata + `image_qc.py`) → saya pilih.
3. Final disetujui → masuk `99_Output/` dan dicatat di `99_Output/Handoff_Log.md`.

## Default (tanpa perlu ditanya)
- Ukuran: `1024x1536` vertikal (sosmed & video), `1024x1024` feed, `1536x1024` banner.
- 3 varian per brief, beda konsep/komposisi, bukan beda kata.
- Setiap scene yang mungkin dipakai video: simpan versi bersih tanpa teks di `1_Clean_Scenes/`.
- Cutout produk untuk animasi: PNG latar transparan.

## Skill terkait
image-generation · image-editing · visual-reference-sourcing · brandkit · copywriting · workplace-tidy · prior-artifact-recovery
