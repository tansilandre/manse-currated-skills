---
name: video-word-timings
description: "Hasilkan timing kata presisi dari voice dengan whisper.cpp, koreksi nama, deteksi kata hilang atau ganda, dan ubah jadi durasi shot. Pakai saat menyiapkan voice-over, mengatur animasi kata-per-kata, menaruh subtitle, atau mencocokkan voice dengan script. Trigger: word timings, timing kata, whisper, subtitle timing, voice over video, sinkron kata, transkrip video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-timing
  updated: 2026-12-04
  source: https://buildwithyerke.com/downloads/free-preview-paper-videos.txt
  tags: [whisper, timings, subtitles, voice, ffmpeg, sync]
---

# Video Word Timings

Semua animasi dan subtitle bergantung pada timing voice. Voice dikunci dulu, baru scene direncanakan.

## Prinsip

- **Voice dulu, scene belakangan.** Durasi shot datang dari voice, bukan dari detik tetap.
- Timing dari speech-to-text, bukan dari perkiraan.
- Kata hilang, ganda, atau salah nama = **take baru**, bukan perbaikan tangan.

## Langkah

### 1. Kunci voice

Voice recorded atau clone. Aturan yang membuat timing bisa dipakai:

- Satu take per kalimat, ambil 2–3 take, simpan yang terbaik, sambung dengan 0.1–0.2 s room tone.
- Angka dan nama ditulis seperti mau didengar ("four thousand two hundred dollars"); layar tetap `$4,200`.
- Voice tetap raw: tidak ada noise removal atau kompresi berat yang mengubah karakter.
- Normalisasi loudness sekali (target voice-over ~-16 sampai -18 LUFS).
- Potong semua silence > ~1 s.
- Kutipan orang lain boleh pakai voice kedua; tandai di script.

Join dengan ffmpeg:

```bash
ffmpeg -f concat -safe 0 -i join.txt -c copy voice_raw.wav
```

Normalisasi:

```bash
ffmpeg -i voice_raw.wav -af loudnorm=I=-17:TP=-1.5:LRA=11 voice.wav
```

### 2. Transkripsi

Whisper lokal (gratis):

```bash
whisper-cli -m models/ggml-large-v3-turbo.bin -f voice.wav -oj -of words
```

Alternatif: Whisper API, ElevenLabs timestamps, Deepgram, AssemblyAI.

### 3. Simpan sebagai word list

Tiap kata punya `text`, `start`, `end`. Format `words.json`:

```json
[{ "text": "four", "start": 0.42, "end": 0.58 },
 { "text": "thousand", "start": 0.58, "end": 0.94 }]
```

### 4. Bandingkan dengan script

- Kata hilang, ekstra, atau ganda → take baru. Jangan ditambal tangan; subtitle akan menampilkan yang salah.
- Koreksi ejaan nama agar cocok dengan script, karena caption menampilkan nama itu.
- Hitung selisih jumlah kata terhadap script; selisih = sinyal kuat untuk take baru.

### 5. Turunkan durasi shot

- Awal dan akhir tiap baris = kapan karakter bicara dan berapa lama shot.
- Cut jatuh setelah kata terakhir dan sound-nya, dengan tail pendek.
- Scene berakhir ~0.15 s setelah yang terakhir dari kata terakhir dan tail sound.

### 6. Kalau pakai video model (format cartoon)

Line dan timing ditulis di plan sebelum ada kredit. Satu scene = satu clip maksimum 30 s. Scene lebih panjang dipecah dua. Model yang bicara dan membuat sound; musik ditambahkan di edit.

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Timing dari detik tetap | Kata tidak sinkron dengan gerakan | Timing dari speech-to-text |
| Menambal kata hilang di JSON | Subtitle menampilkan kata yang tidak diucapkan | Take baru |
| Normalisasi loudness berkali-kali | Karakter voice berubah | Sekali saja |
| Silence panjang dibiarkan | Video terasa mati | Potong > ~1 s |
| Nama tidak dikoreksi | Caption menampilkan nama salah | Koreksi sesuai script |

## Output

```text
2_Timing/
├── voice.wav
└── words.json
```

Provenance: https://buildwithyerke.com/downloads/free-preview-paper-videos.txt , https://buildwithyerke.com/kits/paper-videos/ (TOOLS), https://buildwithyerke.com/guides/cartoon-reels-voices-and-sound/ (2026-12-04).
