# Content Studio

Dibuat dari [manse-currated-skills](https://github.com/tansilandre/manse-currated-skills). Isinya dua ruang kerja Codex yang saling nyambung: **Image Generation** dan **Video Animation**.

## Pakai dalam 3 langkah

| Langkah | Buka Codex di folder | Tempel |
|---|---|---|
| 1. Setup (sekali) ✓ | folder ini | Prompt 1 |
| 2. Gambar | `2_Image_Generation/` | Prompt 2 |
| 3. Video | `3_Video_Animation/` | Prompt 3 |

Langkah 2 dan 3 boleh jalan bersamaan di dua jendela/tab Codex. Teks Prompt 2 dan 3 ada di [README repo](https://github.com/tansilandre/manse-currated-skills#mulai-dalam-3-prompt).

## Isi folder

| Folder | Isi |
|---|---|
| `0_Source/` | Taruh brandkit, packshot produk, logo, dan reference di sini. Codex hanya membaca. |
| `1_Brand/` | Brand Profile: ringkasan brand yang dipakai sesi gambar dan video. |
| `2_Image_Generation/` | Brief → prompt → generate → QC → `99_Output/` |
| `3_Video_Animation/` | Brief → script → aset → Remotion → stills → render → QC → `99_Output/` |

## Gambar ke video

```
2_Image_Generation/99_Output/1_Clean_Scenes/   gambar tanpa teks  ──┐
2_Image_Generation/99_Output/2_Finished_Ads/   iklan jadi           │ disalin oleh sesi video
                                                                     ▼
3_Video_Animation/3_Assets/1_From_Image/  →  animasi Remotion  →  3_Video_Animation/99_Output/
```

Butuh gambar baru untuk video? Sesi video menulis `Asset_Request` di `3_Video_Animation/5_Review/`. Tempel isinya ke sesi gambar.

## Cek & update

- Cek studio: minta Codex "cek studio" (skill `studio-setup`).
- Update skill: jalankan lagi installer dari README repo. Skill lama otomatis dibackup ke `~/.codex/skills-backup/`.
