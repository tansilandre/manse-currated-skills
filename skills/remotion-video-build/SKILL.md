---
name: remotion-video-build
description: "Bangun scene video di Remotion dari reference clip, dengan aturan craft dan daftar larangan yang sudah teruji, plus sound by event. Pakai saat mengedit video di Remotion, membangun scene, menganimasikan kata, memasang sound, atau memeriksa stills sebelum review. Trigger: remotion, render video, edit video kode, bangun scene, animasi kata, sound video, stills video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-build
  updated: 2026-12-04
  source: https://buildwithyerke.com/guides/paper-reels-build/
  tags: [remotion, scenes, craft, sound, animation, stills]
---

# Remotion Video Build

Satu video = satu worker = satu worktree = satu komposisi. Skill ini mengatur **cara membangun scene** agar hasilnya tidak terlihat seperti template.

## Satu reference, satu style family

Tiap scene menyalin **satu** clip referensi dari style family videonya: layout, depth, urutan masuk, dan kameranya. Worker membangun ulang clip itu dengan material video ini.

Scene **tidak** dirakit dari library komponen bersama. Retro 4 video menemukan repeat antar video, dan perbaikannya adalah menghapus komponen terlarang. Aturan ini berlaku sejak 2026-11-26.

Satu video hanya boleh punya satu style family. Header plan menetapkan accent, world, dan font sekali.

## Craft, singkat

- Material nyata jadi hero. Layer hasil generate mendukung: beda depth, punya shadow sendiri.
- Satu accent colour per video. Basis hitam-putih. Font ditetapkan sekali untuk seluruh video.
- Satu scene = satu pikiran, satu pusat (objek, karakter, atau teks). Sisanya lebih tenang.
- Cut terjadi setelah kata terakhir dan sound-nya, dengan tail pendek, supaya tidak terpotong.
- Safe zone 1080×1920: x 120–950, y 246–1620. Hanya gerakan yang boleh melewatinya.
- Tidak ada yang benar-benar diam: tiap landing tetap creeping, scene yang ditahan perlahan membesar, gerakan saling menimpa tail.
- Cut paling kuat maksimal sekali per ~10 s dan tidak dua kali berturut. Yang paling kuat jatuh di momen utama.
- Satu finish untuk semua scene 3D (grade, light, vignette, grain statis).

## Cutout 3D dari image model

Kalau tidak ada benda nyata, image worker membuatnya: cutout bergaya 3D di background transparan, dengan shadow.

- Benda nyata tidak pernah digambar sebagai SVG atau HTML.
- Benda nyata datang dari capture asli atau cutout.
- Daftar image berasal dari scene plan.

## Sound by event

Sound berasal dari **satu set tetap**, dipilih berdasarkan event: kata dapat tick lembut, camera move dapat swing, angka dapat hit. Worker hanya menandai event mana jatuh di frame mana. Worker tidak pernah memilih file atau level.

- Sound yang sama tidak boleh diputar dua kali berturut-turut. Run dari satu gesture jadi satu sound bertahap pitch.
- Satu sound untuk grup yang bergerak bersama.
- Tidak ada sound untuk gerakan di bawah 8% frame.
- Efek 18 dB di bawah voice (quick run 4 dB lebih rendah). Tidak ada kata yang tertutup.
- Music bed satu atau tidak sama sekali; muffled di intro dan end card, ducked di bawah kata.
- Scene berakhir ~0.15 s setelah yang terakhir dari kata terakhir dan tail sound.

## Yang dilarang, dan kenapa

| Larangan | Alasan |
|---|---|
| Library komponen sebagai sumber scene | Retro menemukan video saling mirip |
| Dua style family dalam satu video | Satu tampilan per video |
| White placeholder card (kartu putih hanya berisi angka/baris teks) | Kartu harus menunjukkan benda nyata, mis. profil atau post |
| Phone berisi screenshot desktop | Phone menampilkan layar mobile |
| Container sama (phone, laptop, sheet) dua scene berturut, atau >2× per video | Terjadi di flight-refund-ai |
| Gambar SVG/HTML dari benda nyata, elemen pixel (font pixel, maskot, avatar), stamp, white pill/plate | Benda nyata tampil sebagai dirinya sendiri |
| Worker memilih file sound atau level; sound sama tiga kali berturut | Sound by event menjaga satu kit |
| Screenshot ditahan diam | Layar bergerak tiap 1.5–3 s |

## Langkah build

1. Editor menyalakan satu video worker per video, di worktree dan branch sendiri.
2. Video worker mendaftar cutout yang dibutuhkan scene.
3. Image worker membuat cutout 3D (transparan, shadow).
4. Scene helper membangun 2–3 scene masing-masing, paralel, dari satu reference clip.
5. Video worker memasang sound by event.
6. Video worker memeriksa stills di awal tiap scene dan di momen kunci.
7. Siap review: kirim ke hub, tidak render.

## Pemeriksaan stills (sebelum review)

- Typecheck bersih.
- Stills frame pertama, tengah, dan terakhir tiap scene terlihat benar.
- Ada ≥2 objek depth hasil generate dengan transparansi + shadow, satu di top frame.
- Tidak ada white placeholder card, stamp, atau pill.
- Satu accent colour, satu palette, satu set font.
- Tidak ada teks terpotong; tiap blok teks muat sendiri.
- Safe zone dipatuhi untuk semua elemen diam.

## Kalau mau ubah look

Ubah **reference clip** dan aturan craft. Jangan menambah komponen ke library bersama: itu cara paling cepat membuat semua video berikutnya mirip satu sama lain.

## Output

```text
4_Scenes/
├── SCENE_PLAN.md
├── stills/scene-01.jpg … scene-NN.jpg
└── src/          komposisi Remotion di worktree video
```

Provenance: https://buildwithyerke.com/guides/paper-reels-build/ , https://buildwithyerke.com/guides/talking-head-edit/ (2026-12-04).
