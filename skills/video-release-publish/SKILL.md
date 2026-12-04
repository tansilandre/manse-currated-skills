---
name: video-release-publish
description: "Rilis video setelah final approve: pilih cover dari varian render, siapkan master A dan B, tulis post text per network, catat link dan lisensi musik. Pakai saat video siap rilis, memilih cover, menyiapkan file master, atau memposting video ke beberapa network. Trigger: publish video, rilis video, cover video, master video, post video, upload reels, jadwal publish video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-release
  updated: 2026-12-04
  source: https://buildwithyerke.com/guides/paper-reels-review-release/
  tags: [publish, cover, masters, release, music-license, release-gate]
---

# Video Release & Publish

Tidak ada yang rilis sebelum final approve. Setelah itu satu render lokal menghasilkan semua file yang dibutuhkan. Publisher **tidak** pernah menyalin cover ke folder output secara manual.

## Urutan

1. Pemilik menonton cut di hub dan memberi final approve.
2. Pemilik memilih satu cover dari 3–4 varian.
3. Satu render lokal: master EN, master RU (atau versi bahasa lain), versi Instagram, cover.
4. Editor hand-off ke Publisher: path file final.
5. Publisher worker memposting ke network masing-masing, dengan subtitle dan komentar pertama.
6. Editor merge video, tutup worker, hapus worktree.
7. Simpan link dan teks yang dipakai.

## Cover

- 3–4 varian dibuat dari render, bukan dari file luar.
- Muat safe area 3:4, terbaca di lebar ~200 px.
- Frame pertama feed harus terdiri dari wajah atau hal besar yang terbaca sebagai thumbnail.
- Publisher menolak cover yang tidak dibuat oleh render.

## Dua master (format dengan musik)

| Master | Isi | Tujuan |
|---|---|---|
| A | Satu track musik berlisensi (tenang di awal, membangun, lalu terbuka) | Platform percobaan / jalur utama |
| B | Tanpa musik, hanya voice dan sound scene | Semua network lain; link di bio |

- Tiap track wajib dicatat lisensi dan sumbernya **sebelum** rilis.
- Kalau lisensi belum tercatat, master A tidak boleh keluar.
- Video tidak menyertakan disclosure affiliate; kalau ada link affiliate, baris disclosure diletakkan **di samping** link itu, bukan di video.

## Post text per network

Tiap network dapat teks sendiri dari Director:

```text
| Network | Format | Teks | CTA | Link |
|---|---|---|---|---|
| Instagram | reel | <hook line + 1 konteks> | komentar kata kunci → DM link | <url> |
| TikTok | video | <hook line> | link di bio | <url> |
```

- Tidak ada klaim yang belum dicek di post text.
- Nothing yang tidak tercatat tidak pernah diposting dua kali dengan teks berbeda tanpa alasan.

## Pemeriksaan sebelum publish

- [ ] Final approve sudah ada di hub.
- [ ] Satu render lokal menghasilkan semua master + cover.
- [ ] Cover dipilih dari varian yang dirender.
- [ ] Lisensi musik tercatat (kalau ada musik).
- [ ] Tiap network punya teksnya sendiri dari Director.
- [ ] Subtitle terpasang; komentar pertama (kalau diminta) sudah ditulis.

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Cover disalin manual dari luar render | Cover tidak cocok dengan video | Render yang membuat cover |
| Publish sebelum final approve | Versi belum disetujui keluar publik | Tunggu gate 3 |
| Musik tanpa lisensi tercatat | Rilis bisa ditakedown | Catat lisensi dulu |
| Satu teks untuk semua network | Hook tidak pas di tiap platform | Teks per network |
| Disclosure affiliate di video | Melanggar praktik sumber | Disclosure di samping link |

## Setelah publish

- Simpan link per network + teks yang dipakai di `99_Output/POST.md`.
- Kembalikan note ke reviewer untuk retro: apa yang perlu diubah di library, checklist, atau taste.

Provenance: https://buildwithyerke.com/guides/paper-reels-review-release/ , https://buildwithyerke.com/guides/cartoon-reels-generate-and-cut/ , https://buildwithyerke.com/guides/talking-head-edit/ (2026-12-04).
