---
name: video-script-director
description: "Tulis naskah video pendek yang hook-nya bekerja: cek fakta primer dulu, script tiga beat, storyboard hook 0-3 detik, material list per beat, dan teks per network. Pakai saat menulis naskah video, bikin hook, menyusun storyboard, atau menyiapkan script untuk direview. Trigger: naskah video, script video, hook video, storyboard, bikin naskah, tulis script reels, director video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-script
  updated: 2026-12-04
  source: https://buildwithyerke.com/guides/paper-reels-script/
  tags: [script, hook, storyboard, sources, director, reels]
---

# Video Script Director

Naskah adalah satu-satunya gate sebelum uang keluar. Voice, image, dan kredit video tidak boleh dibuat sebelum script disetujui.

## Input yang dibutuhkan

- Topik dalam satu kalimat, dan **satu** klaim (dua klaim = tidak ada klaim).
- Apa yang penonton harus dapat setelah menonton.
- Format & durasi (ads 15–30 s, paper 30–60 s, cartoon 30–45 s).
- Referensi gaya bila ada (video, file, atau link).
- Bahasa target dan network tujuan.

Kalau satu input hilang dan mengubah hasil, tanya satu hal. Kalau tidak mengubah, pakai default yang wajar dan sebutkan.

## Alur

### 1. Cek fakta lebih dulu

Setiap fakta di luar pengalaman orangnya wajib punya link sumber primer: situs resmi produk, repo, dokumentasi resmi, paper, filing. Bukan ringkasan, bukan blog agregator.

Buat `SOURCES.md`:

```text
| Fakta | Link primer | Dicek tanggal |
|---|---|---|
| Harga naik dari $3,99 ke $4,99 | <link resmi pricing> | 2026-12-04 |
```

Fakta tanpa sumber = dibuang. Jangan pernah mengarang fakta tentang produk.

### 2. Script tiga beat

- **Hook (0–3 s).** Satu angka + satu reversal ("A $3 million offer. She turned it down."), atau satu tanggal + satu klaim. Angka ini akan jadi hal besar pertama di layar — pilih dengan hati-hati.
- **Tengah.** Satu pertanyaan rasa ingin tahu yang dibiarkan terbuka, lalu 2–3 beat yang menjawabnya, masing-masing dengan fakta atau angka sendiri.
- **Akhir.** Baris terkuat di akhir, atau satu baris pelajaran.

Durasi: baca dengan timer. 30–60 s ≈ 650 karakter ≈ 45 s. Kalau kepanjangan, **potong kalimat utuh**, jangan dipercepat.

- Tandai **key words** (biasanya 1–2 per kalimat): kata dan angka yang muncul di layar saat diucapkan.
- Satu kalimat = satu scene (3–4 s).
- Nama dan angka ditulis seperti mau didengar ("four thousand two hundred dollars"); layar tetap menampilkan `$4,200`.
- Klaim pemasaran mengikuti whitelist brand (mis. brandkit §6). Klaim di luar whitelist = tidak masuk script.

### 3. Storyboard hook (0–3 detik)

Tulis sebelum sisa script:

- Apa yang ada di frame 0.
- Apa yang bergerak, pada kata mana.
- Bagian atas frame tidak pernah kosong: satu objek hasil generate berdiri di sana sejak frame pertama.

Aturan hook:

- Frame 0 chest-up atau lebih dekat, di karakter yang merasakan kejutan. Wide shot membuat orang terlalu kecil di phone.
- Wajah beraksi di detik pertama; mata dan mulut terlihat.
- Satu event terlihat ≤ 1.5 s: sesuatu terbang/pecah/masuk, atau potong ke state baru. Dua-shot yang hanya mulutnya bergerak tidak memberi apa pun.
- Kata pertama datang **setelah** event, bukan sebelumnya.
- Cahaya hangat di wajah, bahkan di scene malam. Neon dingin hanya untuk background.
- Premis diucapkan atau di-caption ≤ 2 s. Tidak ada text card menutupi aksi sebelum 3 s.
- Frame pertama juga cover feed: harus terbaca di ukuran thumbnail. Wajah, bukan jalanan.

### 4. Material list per beat

Untuk tiap beat, tulis material nyata yang dibutuhkan: halaman persis, repo, README image, atau screenshot. Sertakan link. Video worker mengumpulkan file dan mencatat sumbernya; **scene plan baru ditulis setelah material ada**, karena apa yang ditemukan menentukan scene mana yang bekerja.

### 5. Teks per network

Tulis versi pendek per platform (hook line, satu baris konteks, satu pertanyaan atau CTA). Tidak ada klaim yang belum dicek.

### 6. Cek sebelum gate

- Hook memenuhi semua aturan di atas.
- Satu emosi/pesan per baris; baris kedua soal emosi lain jadi baris sendiri.
- Durasi pas saat dibaca dengan timer.
- Tiap fakta punya link.
- Tidak ada dua klaim dalam satu video.

## Dialog hidup (untuk format cerita)

- Karakter saling bicara: memotong, bicara bersamaan, bereaksi.
- Satu emosi per baris; napas, desahan, tawa dapat baris sendiri dengan detiknya.
- Ringkasan peristiwa terasa kering — tulis scene-nya, bukan ringkasannya.
- Cast tetap (kalau seri): wajah, baju, dan suara sama di setiap episode.
- Durasi target 30–45 s, maksimum keras 60 s. Kalau scene melar, potong; jangan dipanjangkan.

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Wide street shot di frame 0 | Orang tak terbaca di feed | Frame 0 chest-up dengan wajah |
| Ringkasan, bukan scene | Cerita kehilangan pace | Dialog hidup, karakter bereaksi |
| Dua emosi dalam satu baris | Voice tak bisa membawa keduanya | Satu emosi per baris |
| Text card menutupi aksi awal | Penonton membaca kartu, melewatkan event | Tidak ada kartu sebelum 3 s |
| Lebih dari 60 s | Keluar format, penonton ikut keluar | Potong yang melar |
| Fakta tanpa link | Tidak bisa dipertahankan | Link primer atau buang |

## Output yang diharapkan

```text
1_Script/
├── SCRIPT_v1.0.md      script + key words bold + durasi terukur
├── SOURCES.md          tabel fakta → link primer
└── HOOK.md             storyboard 0-3 s + catatan frame 0
```

Provenance: https://buildwithyerke.com/guides/paper-reels-script/ , https://buildwithyerke.com/guides/cartoon-reels-script/ , https://buildwithyerke.com/downloads/free-preview-paper-videos.txt (2026-12-04).
