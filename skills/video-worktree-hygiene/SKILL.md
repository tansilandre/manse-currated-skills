---
name: video-worktree-hygiene
description: "Satu video, satu folder, satu branch, satu worktree: cara memisahkan pekerjaan video agar dua video tidak pernah berbagi file, plus urutan merge dan bersih-bersih setelah publish. Pakai saat memulai video baru, membuka pekerjaan paralel, menggabungkan hasil, atau membersihkan folder setelah rilis. Trigger: worktree video, branch video, paralel video, bersihkan folder video, merge video, beberapa video sekaligus."
license: MIT
metadata:
  version: 1.0.0
  author: tansilandre
  category: video-ops
  domain: video-workspace
  updated: 2026-12-04
  source: https://buildwithyerke.com/guides/parallel-workers-own-worktree/
  tags: [worktree, git, branch, parallel, cleanup, workspace]
---

# Video Worktree Hygiene

Dua video yang berbagi folder akan saling menimpa. Aturan ini murah dan mencegah kehilangan versi.

## Aturan

- Satu video = satu folder kerja = satu branch = satu worktree dari repo studio.
- Worktree dibuat dari branch dasar yang stabil, bukan dari folder kerja orang lain.
- Worker tidak pernah menulis di luar folder videonya.
- Video yang sudah publish di-merge ke branch dasar, worktree dihapus, worker ditutup.

## Struktur

```text
4_Video/
├── studio/                      repo Remotion, branch dasar: main
└── <Topic>_VideoAds_v1/         folder kerja video
    ├── 0_Source/                mentah, tidak diedit
    ├── 1_Script/
    ├── 2_Timing/
    ├── 3_Material/
    ├── 4_Scenes/                komposisi di worktree studio
    ├── 5_Review/
    └── 99_Output/
```

Worktree studio untuk video ini berada di `4_Video/worktrees/<slug>` dan branch-nya `video/<slug>`.

## Mulai video baru

```bash
cd /Users/manse/Documents/Dermally_Demo/4_Video/studio
git worktree add ../worktrees/babyskin-ads-v1 -b video/babyskin-ads-v1 main
```

Jangan memakai `git checkout` di folder studio bersama untuk pekerjaan video: itu mencemari video lain.

## Selama kerja

- Satu worker, satu worktree. Bila ada beberapa worker, maksimal 4 yang berjalan; sisanya antre.
- Dua worker hanya jalan bersamaan kalau tidak berbagi file dan tidak saling menunggu.
- Jangan mengubah file bersama (mis. package.json, komponen yang dipakai semua video) tanpa memberi tahu Head; perubahan bersama harus masuk branch dasar lebih dulu.

## Setelah publish

1. Merge `video/<slug>` ke `main` lewat gate (approve + check hijau di head yang sama).
2. Hapus worktree:

```bash
cd /Users/manse/Documents/Dermally_Demo/4_Video/studio
git worktree remove ../worktrees/babyskin-ads-v1
git branch -d video/babyskin-ads-v1
```

3. Tutup worker/thread terkait.
4. Pastikan `99_Output` berisi file final dan `POST.md`, bukan draft.
5. Catat di retro: apa yang perlu dipindah ke branch dasar (komponen, font, palette) agar video berikutnya tidak mengulang.

## Pemeriksaan

- [ ] `git worktree list` tidak menunjukkan worktree nyasar.
- [ ] Tidak ada dua video menulis file dengan path yang sama.
- [ ] Perubahan bersama masuk `main`, bukan di worktree satu video.
- [ ] Worktree dihapus setelah publish, branch lokal dibersihkan.

## Kesalahan umum

| Kesalahan | Akibat | Yang benar |
|---|---|---|
| Dua video di satu folder | Versi saling menimpa | Satu video, satu worktree |
| `git checkout` di studio bersama | Video lain ikut berubah | `git worktree add` |
| Mengubah file bersama di worktree video | Konflik di semua video | Perubahan bersama ke `main` dulu |
| Worktree dibiarkan hidup | Folder menumpuk, branch nyasar | Hapus setelah publish |

Provenance: https://buildwithyerke.com/guides/parallel-workers-own-worktree/ , https://buildwithyerke.com/guides/paper-reels-build/ , https://buildwithyerke.com/guides/paper-reels-review-release/ (2026-12-04).
