---
name: prior-artifact-recovery
description: "Temukan file dari percakapan lama, cek state, baru jalankan."
metadata:
  version: 1.0.0
  category: workspace-ops
  domain: artifact-recovery
  updated: 2026-12-09
  tags: [session-search, mtime, verify, state, installer]
---

# Prior Artifact Recovery

Menemukan file, script, atau output yang dibuat di percakapan sebelumnya, memastikan isinya masih utuh, dan memverifikasi state sistem sebelum menyarankan atau menjalankannya. **Tidak** membuat artefak baru dan tidak mengganti isi file lama.

## When to Use

- "kemarin script X di mana?"
- "file yang kita buat minggu lalu"
- "jalankan lagi script update itu"
- Mencari output, screenshot, atau arsip dari sesi sebelumnya.

## Procedure

1. Cari riwayat sesi dulu. Muat `session_search` lewat `search_tools` (`select:session_search`), lalu query kata kunci + rentang waktu, mis. `{query:"script update seira install zip", since:"5d", limit:20}`. Pertajam dengan istilah teknis: nama file, versi, sha256.
2. Cari di filesystem, terbaru dulu: `ls -lt <dir> | head -40` di folder workspace bersama **dan** di `<...>/task-workspaces/<id>/`. Artefak per-task sering tersisip di task-workspaces, bukan di workspace bersama.
3. Filter nama bila perlu: `mdfind -name "<kata>" -onlyin <root>`, lalu saring ekstensi (`*.sh`, `*.zsh`, `*.command`, `*.js`, `*.py`).
4. Baca file kandidat penuh dengan `read_file` sebelum melaporkan. Jangan meringkas dari nama file saja.
5. Verifikasi state sistem **sekarang** sebelum menyarankan menjalankan: mis. versi terpasang vs target lewat `/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' <app>/Contents/Info.plist`, dan cek zip/folder sumber masih ada.
6. Laporkan path absolut + ringkas isi + apakah script sudah pernah dijalankan + state nyata, lalu tanya dulu sebelum menjalankan.

## Pitfalls

- Jangan jalankan installer/updater tersimpan tanpa verifikasi versi dan state dulu: bisa memasang ulang, menutup app, atau menimpa backup. Cek state, baru konfirmasi.
- Konfirmasi sebelum aksi yang menutup aplikasi atau mengganti software terpasang, dan sebut dampaknya (mis. "app akan tertutup sebentar").
- Jangan rekonstruksi isi script dari ingatan; baca file aslinya, karena hasil rekonstruksi bisa berbeda dari yang pernah disetujui.

## Verification

Path yang dilaporkan ada (`ls -l <path>`) dan state yang disebut (mis. versi terpasang) cocok dengan cek live.