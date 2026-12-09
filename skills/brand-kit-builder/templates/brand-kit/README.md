# <Nama Brand> — Brand Kit v1.0

Status: DRAFT · Tanggal: <tanggal> · Disusun untuk: <nama usaha>
Jalur: <A: brandkit lama dirapikan / B: dari logo, website, foto produk / C: wawancara singkat (starter kit)>
Ringkasan untuk sesi gambar & video: `1_Brand/Brand_Profile_v1.0.md`

## Cara baca tanda

| Tanda | Arti |
|---|---|
| `sumber: ...` | Diambil dari file di `0_Source/`, URL publik (dengan tanggal akses), atau jawaban pemilik (dengan tanggal). |
| `[ASUMSI]` | Belum ada sumber. Usulan sementara, menunggu persetujuan pemilik. |
| `[DISETUJUI 2026-01-31]` | Asumsi yang sudah disetujui pemilik pada tanggal itu. |

Selama status DRAFT, file boleh diedit langsung. Setelah FINAL, perubahan apa pun = folder versi baru (`Brand_Kit_v1.1/`), bukan menimpa.

## Isi kit

| Bagian | File | Dipakai untuk |
|---|---|---|
| General | `01-general/brand-guidelines.md` | Positioning, audiens, kepribadian, logo, palet, tipografi, do/don't |
| Board (opsional) | `01-general/brand-board.html` | Satu halaman visual dari token; buka di browser |
| Image generation | `02-image-generation/image-generation-brandkit.md` | STYLE BLOCK, NEGATIVE BLOCK, identitas produk per SKU, resep prompt |
| Video | `03-video/video-brandkit.md` | Gaya gerak, caption, safe zone, musik, voice-over, end card |
| Copywriting | `04-copywriting/copy-voice.md` | Nada, kata pakai/hindari, CTA, whitelist klaim bersumber |
| Token | `assets/brand-tokens.css` | Warna, font, radius sebagai CSS variables (HTML, Remotion) |

## Aset (salinan bernama versi; asli tetap di 0_Source/)

| File di kit | Asal | sha256 (12) | Catatan |
|---|---|---|---|
| `assets/logo/Logo_Main_v1.0.png` | `0_Source/<path logo asli>` | <hash> | <master, latar terang> |

Hash diisi dari tabel "Aset" hasil `check_kit.py`.

## Sumber yang dipakai

| Sumber | Jenis | Dipakai untuk |
|---|---|---|
| `0_Source/<file>` | <logo / foto produk / PDF panduan> | <palet primary, identitas produk> |
| <https://alamat-website> (diakses <tanggal>) | website | <font, warna CSS, deskripsi> |
| Jawaban pemilik <tanggal> | wawancara | <audiens, kepribadian, klaim> |

## QC terakhir

Verdict `check_kit.py`: <SIAP FINAL / DRAFT / BELUM LOLOS> · tanggal <tanggal>

## Riwayat versi

| Versi | Tanggal | Perubahan | Disetujui pemilik |
|---|---|---|---|
| v1.0 | <tanggal> | Versi pertama | <belum / tanggal> |
