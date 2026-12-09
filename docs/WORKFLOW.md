# Workflow: gambar dan video bekerja bersama

Content Studio memakai **dua sesi Codex** yang berbagi satu brand dan satu jalur serah-terima file.

```mermaid
sequenceDiagram
  participant U as Kamu
  participant I as Sesi gambar (2_Image_Generation)
  participant V as Sesi video (3_Video_Animation)
  U->>I: Prompt 2 + brief gambar
  I->>U: brief + prompt (Gate 1)
  I->>U: 3 varian + tabel QC (Gate 2)
  U->>I: pilih A
  I->>I: simpan ke 99_Output/1_Clean_Scenes + Handoff_Log
  U->>V: Prompt 3 + ide video
  V->>V: baca 99_Output sesi gambar, salin ke 3_Assets/1_From_Image
  V->>U: Asset_Request (cutout + plate latar)
  U->>I: tempel Asset_Request
  I->>I: buat cutout + plate, catat di Handoff_Log
  V->>U: script + shot list (Gate 1), stills (Gate 2)
  V->>U: render + Gate Report video_gate.py (Gate 3)
```

## Kenapa dua sesi

- **Paralel:** gambar dan video bisa dikerjakan bersamaan di dua jendela/tab Codex.
- **Aman:** sandbox Codex hanya mengizinkan menulis di folder tempat sesi dibuka. Sesi video tidak bisa merusak file sesi gambar; ia hanya membaca lalu menyalin.
- **Konteks bersih:** tiap sesi hanya memuat skill dan aturan yang relevan (AGENTS.md per folder).

## File yang menghubungkan kedua sesi

| File | Ditulis oleh | Dibaca oleh | Isi |
|---|---|---|---|
| `1_Brand/Brand_Profile_vX.Y.md` | Sesi setup (Prompt 1) | Keduanya | Palet, STYLE BLOCK, NEGATIVE BLOCK, identitas produk, whitelist klaim, font, voice, gaya gerak |
| `2_Image_Generation/99_Output/1_Clean_Scenes/` | Sesi gambar | Sesi video | Scene tanpa teks, cutout transparan, plate latar |
| `2_Image_Generation/99_Output/Handoff_Log.md` | Sesi gambar | Sesi video | Tabel file final: jenis, ukuran, sha256, catatan untuk video |
| `3_Video_Animation/5_Review/Asset_Request_*.md` | Sesi video | Kamu → sesi gambar | Daftar gambar yang dibutuhkan video |
| `3_Video_Animation/3_Assets/Assets_Log.md` | Sesi video | Kamu | Asal setiap aset + sha256 + lisensi audio |

## Tiga gate per workflow

Gate adalah titik di mana Codex **berhenti dan menunggu kamu**. Kalau kamu bilang "langsung saja", Codex boleh melewati Gate 1.

| Gate | Gambar | Video |
|---|---|---|
| 1 | Brief + prompt | Brief + script & shot list |
| 2 | Hasil + tabel QC → kamu pilih | Stills (frame kunci) → sebelum render mp4 |
| 3 | Final → `99_Output/` | Render lolos `video_gate.py` → `99_Output/` |

## Contoh percakapan

**Sesi gambar**
> Kamu: buat foto produk untuk reels, suasana kamar mandi pagi
>
> Codex: brief `Hero_Bathroom v1.0` (1024x1536, 3 varian: close-up, tangan memegang botol, flat lay) + prompt. Oke?
>
> Kamu: oke
>
> Codex: 3 gambar + tabel QC. B: jari kiri cacat → revisi. A dan C lolos. Pilih?
>
> Kamu: A, dan bikinin cutout botolnya juga
>
> Codex: `99_Output/1_Clean_Scenes/Hero_Bathroom_v1.0.png` dan `Bottle_Cutout_v1.0.png` (alpha 52% transparan), dicatat di Handoff_Log.

**Sesi video** (bersamaan)
> Kamu: bikin Product Reveal 15 detik dari Hero_Bathroom
>
> Codex: script 4 shot + shot list. Shot 2 butuh plate latar tanpa botol → `5_Review/Asset_Request_Reveal_v1.0.md`. Tempel ke sesi gambar ya.
>
> Kamu: (tempel di sesi gambar, lalu kembali) sudah ada platenya
>
> Codex: 11 stills di `5_Review/stills/`. Oke untuk render?
>
> Kamu: oke
>
> Codex: render `Reveal_v1.0.mp4`, Gate Report: LOLOS (1080x1920, 30 fps, 15.00 s, −18.2 LUFS, TP −2.1 dBTP, tidak ada bagian beku). Salin ke `99_Output/`?

## Aturan yang sama di kedua sesi

- `0_Source/` hanya dibaca.
- Versi baru = file baru (`_v1.1`), tidak pernah menimpa.
- Hanya hasil yang disetujui yang masuk `99_Output/`.
- Reference = gaya, bukan bahan salin. Produk persis seperti packshot.
- Klaim hanya dari whitelist Brand Profile.
- Tidak ada API berbayar, instalasi software, atau posting tanpa izin kamu.

## Tips

- Beri nama yang sama di kedua sesi (mis. `Hero_Bathroom`) supaya mudah dilacak.
- Untuk video, minta gambar **tanpa teks**; teks dianimasikan di Remotion supaya tajam dan bisa diedit.
- Zoom Ken Burns maksimal ±15% pada gambar 1024 px. Butuh zoom besar? Minta detail shot terpisah.
- Satu video = satu folder di `4_Edit/`. Mau beberapa video paralel? Buka beberapa sesi video, masing-masing mengerjakan folder sendiri (lihat skill `video-worktree-hygiene` kalau memakai git).
