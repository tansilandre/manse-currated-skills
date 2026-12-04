---
name: video-qc-checklist
description: "Checklist QC video satu halaman yang bisa ditandai sebelum render dan publish, plus cara memblokir hanya dengan bukti terukur. Pakai saat mereview video, memeriksa hasil render, memutuskan sebuah video layak publish, atau menulis verdict review. Trigger: qc video, review video, cek video, kelayakan video, checklist video, verdict video, quality control video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-qc
  updated: 2026-12-04
  source: https://buildwithyerke.com/downloads/free-preview-paper-videos.txt
  tags: [qc, checklist, review, verdict, evidence, render]
---

# Video QC Checklist

Dipakai reviewer untuk memberi satu verdict, dan siapa pun untuk menandai sebelum render. Setiap baris bisa dicek dengan mata atau perintah — bukan opini.

## Script dan voice

- [ ] Hook mendarat di 3 detik pertama: satu angka dan satu reversal, atau satu tanggal dan satu klaim; angka jadi hal besar pertama di layar.
- [ ] 30–60 s (atau 15–30 s untuk ads); tiap fakta terlacak ke sumber primer; tidak ada silence > ~1 s di voice.
- [ ] Word timings dicek terhadap script (nama dan angka).

## Tiap scene

- [ ] Satu pikiran, satu pusat; sisanya lebih tenang.
- [ ] Kalau benda nyata ada, dia jadi hero; screenshot tidak pernah ditahan diam: layar berubah tiap 1.5–3 s.
- [ ] ≥2 objek depth hasil generate dengan transparansi asli dan shadow; satu di top frame; beda dari scene tetangga.
- [ ] Container sama (phone, laptop, sheet) tidak dua scene berturut, maksimal 2× per video.
- [ ] Satu palette, satu set font, satu ground; tidak ada hex acak; maksimal satu accent per frame.
- [ ] Hero berwarna, pendukung hitam-putih atau desaturasi; tidak ada apa pun menutupi wajah.
- [ ] Tiap kata, angka, dan aksi mendarat di kata yang diucapkan — tidak pernah telat.
- [ ] Satu blok teks per beat; look headline tidak diulang dua kali berturut; teks muat sendiri, tidak terpotong.
- [ ] Semua elemen diam di dalam safe zone (x 120–950, y 246–1620 dari 1080×1920); hanya motion yang melewatinya.
- [ ] Tidak ada yang benar-benar diam: tiap landing tetap creeping; held scene perlahan membesar; tiap gerakan menimpa tail gerakan sebelumnya.
- [ ] Cut dengan top speed; cut kuat maksimal sekali per ~10 s dan tidak dua kali berturut; yang paling kuat di momen utama.
- [ ] Satu finish di semua scene 3D (grade, light, vignette, grain statis).
- [ ] Tidak ada pixel art, stamp, white pill, clip-art sparkle, atau gambar tangan benda nyata.

## Sound

- [ ] Tiap gesture terdengar di frame yang bermakna (whoosh puncak di frame tercepat, hit di sentuhan).
- [ ] Satu sound untuk grup yang bergerak bersama; run gesture sama menaik pitch, bukan file sama tiga kali.
- [ ] Tidak ada sound untuk gerakan < 8% frame.
- [ ] Efek 18 dB di bawah voice (quick run 4 dB lebih rendah); tidak ada kata tertutup.
- [ ] Satu music bed atau tidak sama sekali; muffled di intro dan end card, ducked di bawah kata.
- [ ] Tiap scene berakhir ~0.15 s setelah yang terakhir dari kata terakhir dan tail sound; tidak ada terpotong.

## Sebelum render

- [ ] Project typecheck bersih; stills frame pertama, tengah, dan terakhir tiap scene terlihat benar.
- [ ] Sudah ditonton full speed dengan sound, lalu sekali lagi di ukuran phone.
- [ ] Material nyata membawa baris sumber; lisensi sound dan musik menutup social video.
- [ ] Render 1080×1920, 30 fps, H.264; mp4-nya ditonton sekali; frame pertama bukan hitam.
- [ ] Cover muat safe area 3:4 dan terbaca di lebar ~200 px.

## Setelah publish

- [ ] Tiap note review jadi library fix, baris checklist, taste example, atau dibuang sadar.

## Cara memberi verdict

Satu verdict per spec. Spec mencantumkan commit, target, dan hasil check.

| Verdict | Syarat | Tindak lanjut |
|---|---|---|
| **APPROVE** | Nol finding kritis | Pemilik jalankan gate final |
| **CHANGES_REQUESTED** | ≥1 finding kritis | Kembali ke worker, satu fix round |
| **BLOCKED** | Input kurang (mis. tidak ada screenshot untuk perubahan look) | Pemilik melengkapi input, review ulang; tidak dihitung round |

## Aturan bukti

- Blocking **hanya** dengan bukti: nama file/still, timestamp, dan alasan yang dinamai dari checklist ini.
- Finding di luar itu jadi satu baris follow-up: tidak dihitung, tidak membuka round.
- Ragu tidak memblokir.
- Reviewer tidak mengedit, tidak checkout, tidak menjalankan kode, tidak render.
- Hasil yang head-nya sudah bergerak tidak diberi verdict.

## Format laporan (ringkas)

```text
Verdict: CHANGES_REQUESTED
Head: <sha/timestamp>   Target: <versi>
Critical: 2
- scene-04, 00:03.4 — white placeholder card (checklist "Tiap scene")
- audio, 00:11.2 — efek < 8% frame (checklist "Sound")
Follow-ups: 1
- scene-02, 00:07.0 — margin kiri tipis, tidak memblokir
```

Provenance: https://buildwithyerke.com/downloads/free-preview-paper-videos.txt , https://buildwithyerke.com/downloads/free-preview-image-cartoons.txt , https://buildwithyerke.com/guides/reviewer-role/ (2026-12-04).
