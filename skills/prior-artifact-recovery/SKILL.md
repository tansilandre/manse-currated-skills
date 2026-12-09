---
name: prior-artifact-recovery
description: "Temukan file, script, atau output dari sesi Codex sebelumnya lewat riwayat sesi dan filesystem, baca isinya, cek state live, lalu tanya dulu sebelum menjalankan. Pakai saat user bertanya kemarin script X di mana, file yang kita buat minggu lalu, atau minta menjalankan lagi script lama."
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

1. **Cari riwayat sesi Codex dulu.** Riwayat tersimpan sebagai JSONL di `${CODEX_HOME:-$HOME/.codex}/sessions/YYYY/MM/DD/rollout-<waktu>-<id>.jsonl`. Sesi lama bisa sudah dikompres jadi `.jsonl.zst`, dan sesi yang diarsipkan pindah ke `${CODEX_HOME:-$HOME/.codex}/archived_sessions/` (flat, tanpa subfolder tanggal).
   ```bash
   CH="${CODEX_HOME:-$HOME/.codex}"
   # rg -z ikut membaca .jsonl.zst; urutkan path supaya yang terbaru di bawah
   rg -z -l -i "script update" "$CH/sessions" "$CH/archived_sessions" 2>/dev/null | sort | tail -20
   # tanpa rg: grep untuk .jsonl, zstdgrep untuk .jsonl.zst
   grep -rli "script update" "$CH/sessions" --include='*.jsonl' | sort | tail -20
   ```
   Batasi rentang waktu lewat folder tanggal (mis. `"$CH/sessions/2026/12"`). Pertajam dengan istilah teknis: nama file, versi, sha256. Dari baris yang cocok, ambil path file yang disebut dan `cwd` di baris `session_meta`.
2. **Buka sesinya kalau perlu konteks.** `codex resume` membuka picker sesi (default hanya sesi dari folder saat ini; `--all` untuk semua folder, `--last` untuk sesi terakhir). Ini opsional; untuk menemukan path, hasil pencarian langkah 1 biasanya cukup.
3. **Cari di filesystem proyek, terbaru dulu.** `ls -lt <dir> | head -40` di folder proyek dan subfolder kerjanya, atau `find <root> -type f -mtime -7 -name '*<kata>*'`. Saring ekstensi bila perlu (`*.sh`, `*.zsh`, `*.command`, `*.ps1`, `*.js`, `*.py`). Pintasan opsional di macOS: `mdfind -name "<kata>" -onlyin <root>`.
4. **Baca file kandidat penuh** sebelum melaporkan. Jangan meringkas dari nama file saja.
5. **Verifikasi state sistem sekarang** sebelum menyarankan menjalankan: mis. versi terpasang vs target (`<app> --version`, package manager, atau di macOS `/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' <app>/Contents/Info.plist`), dan cek zip/folder sumber masih ada.
6. **Laporkan, lalu tanya.** Path absolut + ringkas isi + apakah script sudah pernah dijalankan (cek riwayat sesi) + state nyata. Tanya dulu sebelum menjalankan apa pun.

## Pitfalls

- Jangan jalankan installer/updater tersimpan tanpa verifikasi versi dan state dulu: bisa memasang ulang, menutup app, atau menimpa backup. Cek state, baru konfirmasi.
- Konfirmasi sebelum aksi yang menutup aplikasi atau mengganti software terpasang, dan sebut dampaknya (mis. "app akan tertutup sebentar").
- Jangan rekonstruksi isi script dari ingatan; baca file aslinya, karena hasil rekonstruksi bisa berbeda dari yang pernah disetujui.

## Verification

Path yang dilaporkan ada (`ls -l <path>`) dan state yang disebut (mis. versi terpasang) cocok dengan cek live.