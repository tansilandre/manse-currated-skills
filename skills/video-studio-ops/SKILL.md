---
name: video-studio-ops
description: "SOP studio video AI: peran dan tahap kerja (bisa dijalankan satu sesi Codex atau orang + Codex), tiga gate manusia, jalur idea-to-publish, dispatch worker, one-video-one-worktree, cap dua fix round, dan retro wajib. Pakai saat mengatur produksi video, memimpin tim video, menentukan siapa mengerjakan apa, atau memutuskan kapan sebuah video boleh render dan publish. Trigger: studio video, produksi video, tim video, alur video, gate approve, review video, retro video, render video, publish video."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-production
  updated: 2026-12-04
  source: https://buildwithyerke.com/systems/video-studio/
  tags: [video, studio, coordinator, gate, worktree, retro, remotion]
---

# Video Studio Ops

SOP operasional studio video AI. Skill ini bukan tentang cara mengedit satu video — ini tentang **siapa melakukan apa, di urutan apa, dan kapan manusia harus memutuskan**. Diadaptasi dari sistem video studio buildwithyerke.com (terverifikasi 2026-12-04).

## Prinsip inti

| Prinsip | Isi | Kenapa |
|---|---|---|
| Satu langkah, satu pemilik | Tidak ada langkah tanpa owner bernama | Tidak ada kerja jatuh di celah |
| Koordinator tidak menulis produk | Dia merencanakan, menulis kontrak, dan mengawal gate | Hasil tetap sesuai kontrak |
| Satu video, satu worktree | Tiap video punya folder + branch git sendiri | Dua video tak pernah berbagi file |
| Tidak ada render sebelum final approve | Note di satu frame jauh lebih murah dari satu render | Hemat waktu dan biaya |
| Maksimal 2 fix round | Lewat itu: pecah task, redesign, atau tanya manusia | Point-fix menumpuk, task melenceng |
| Retro wajib | Tiap note jadi library fix / checklist line / taste example / dibuang sadar | Kualitas naik per video |

## Tiga gate manusia

```
Goal → [GATE 1: approve script] → build → [GATE 2: review per frame + pilih cover] → [GATE 3: final approve] → render → publish → retro
```

- **Gate 1 — script.** Tidak ada voice, image, atau kredit video sebelum script disetujui. Kalau ditolak, hanya baris yang disebut yang diubah, lalu gate lagi.
- **Gate 2 — review.** Tonton cut di hub, klik frame, tinggalkan note. Note berlaku untuk semua momen serupa, bukan hanya frame itu. Fix loop sampai disetujui.
- **Gate 3 — final approve.** Tidak ada render untuk rilis sebelum gate ini. Cover dipilih di gate ini juga.

## Peran

Peran di bawah adalah topi kerja dan tahap, bukan bot terpisah. Satu sesi Codex (atau orang + Codex) boleh memegang beberapa peran, asal urutan, gate, dan kolom "yang tidak boleh" tetap dipatuhi: tulis kontrak dulu baru kerjakan, dan approve tetap di tangan pemilik (Codex tidak meng-approve script atau hasil buatannya sendiri). Worker bisa berupa langkah berurutan di sesi yang sama, atau sesi/sub-agent terpisah bila tersedia.

| Peran | Tugas | Yang tidak boleh |
|---|---|---|
| Pemilik (orang) | Set goal, approve script, review, pilih cover, final approve | — |
| Head / Koordinator | Intake, pilih tier, tulis kontrak task, dispatch worker, gate, hand-off ke Publisher, tutup kerja | Menulis produk, merge tanpa gate |
| Director | Cek fakta, tulis script + hook storyboard + material list + teks per network | Approve script sendiri |
| Editor | Mulai satu worker per video, sampaikan note 1:1, render sekali setelah approve, bersihkan worktree | Publish |
| Publisher | Koordinasi; worker-nya posting file yang sudah approved | Render, ubah file approved |
| Reviewer | Baca hasil vs kontrak, satu verdict, blokir hanya dengan bukti | Edit, render, approve di platform |
| Workers | Satu job masing-masing: voice, material, image, scene, render | Keluar dari worktree-nya |

## Jalur umum (adaptasi 15 langkah)

| # | Langkah | Owner | Output | Stop rule |
|---|---|---|---|---|
| 1 | Goal & idea | Pemilik | Apa yang penonton dapat | — |
| 2 | Cek fakta | Director | Fakta bersumber | Fakta tanpa sumber dibuang |
| 3 | Script + hook storyboard | Director | Script timed | **Gate 1** |
| 4 | Mulai worker | Editor | 1 worktree per video | — |
| 5 | Voice + material + image | Workers (paralel) | File terkunci | Material sebelum scene plan |
| 6 | Scene di Remotion + sound | Worker | Stills siap review | Typecheck bersih |
| 7 | Review | Pemilik + Reviewer | Note per frame | **Gate 2** |
| 8 | Fix note | Worker | Quick check ~30 s | Loop sampai approve |
| 9 | Final approve | Pemilik | — | **Gate 3** |
| 10 | Render sekali | Worker | Master + cover | Tanpa approve, tidak render |
| 11 | Hand-off | Editor | Path file final | — |
| 12 | Publish | Publisher worker | Post + link | Setelah final approve |
| 13 | Bersihkan | Editor | Merge, tutup worker, hapus worktree | — |
| 14 | Retro | Reviewer | Perbaikan library | Wajib |

## Kontrak task (untuk worker murah)

Kontrak yang tidak bisa disalahpahami punya lima bagian:

1. **Tier** di baris pertama (T0–T3 atau padanan kita: ringan/sedang/berat).
2. **Goal** satu kalimat.
3. **Requirement bernomor** — apa yang harus jadi, bisa dicek satu per satu.
4. **Must-not-change** — file, folder, dan aturan yang tidak boleh disentuh.
5. **Satu check** — perintah persis yang harus hijau.

Worker murah melakukan apa yang teksnya bilang. Kalau teksnya menyisakan ruang menebak, dia akan menebak.

## Worktree dan paralel

- Satu task = satu branch = satu worktree = satu pull request.
- Maksimal 4 task berjalan bersamaan; sisanya antre.
- Dua task hanya jalan bersamaan kalau tidak berbagi file dan tidak saling menunggu.
- Task berikutnya baru mulai setelah dependency-nya merge.
- Bersihkan setelah publish: merge, tutup worker, hapus worktree.

## Fix round

- Note/finding non-kritis tidak membuka round; jadikan satu follow-up.
- Verdict BLOCKED (input kurang) tidak dihitung round.
- Dua round dengan finding kritis → stop point-fix, pecah task atau tanya pemilik.
- Reviewer membaca ulang **seluruh kelas defect**, bukan hanya baris yang disebut.

## Retro

Tiap note review harus berakhir jadi salah satu dari empat:

1. **Library fix** — komponen/aturan di kode.
2. **Checklist line** — tambahan di `video-qc-checklist`.
3. **Taste example** — contoh baik/buruk yang bisa dirujuk.
4. **Dibuang sadar** — dengan alasan tertulis.

Retro yang tidak menghasilkan apa-apa berarti review-nya tidak dibaca.

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Render sebelum final approve | Waktu & uang habis untuk versi yang belum disetujui | Note dulu, render sekali |
| Dua video berbagi folder | File saling menimpa, versi hilang | Satu video, satu worktree |
| Koordinator memperbaiki sendiri | Branch tidak lagi sesuai kontrak worker | Kembalikan ke worker di branch yang sama |
| Reviewer dari model yang sama dengan builder | Blind spot sama | Reviewer provider lain, atau blokir hanya dengan bukti terukur |
| Round ketiga | Task melenceng dari kontrak | Pecah, redesign, atau tanya pemilik |

## Batas

**Termasuk:** alur, peran, gate, kontrak task, worktree, fix round, retro.
**Tidak termasuk:** aturan craft per scene (lihat `remotion-video-build`), checklist QC (lihat `video-qc-checklist`), tata cara publish (lihat `video-release-publish`).

Provenance: diekstrak dari https://buildwithyerke.com/systems/video-studio/ dan https://buildwithyerke.com/guides/coordinator-role/ (2026-12-04).
