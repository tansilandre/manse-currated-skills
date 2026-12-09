# <Nama Brand> — Brand Guidelines v1.0

Panduan umum brand. Setiap baris punya `sumber:` atau tanda `[ASUMSI]`. Nilai teknis (HEX, font) juga ada di `../assets/brand-tokens.css`.

## 1. Brand dalam satu kalimat

<Nama Brand> adalah <kategori> untuk <siapa>, yang <manfaat/beda utama>. — sumber: <file / jawaban pemilik + tanggal>

- Tagline (opsional): "<tagline>" — sumber: <...>
- Kategori dan harga: <mis. camilan rumahan, Rp15–40 rb> — sumber: <...>

## 2. Audiens

| Hal | Isi | Sumber |
|---|---|---|
| Pembeli utama | <usia, situasi hidup, kota> | <...> |
| Masalah yang mereka rasakan (kata mereka sendiri) | <"..."> | <ulasan / chat pelanggan / [ASUMSI]> |
| Tempat mereka bertemu brand | <IG / TikTok / Shopee / WhatsApp / toko fisik> | <...> |
| Alasan mereka beli | <...> | <...> |

## 3. Kepribadian

| Kami | Tapi bukan | Sumber |
|---|---|---|
| <hangat> | <lebay> | <...> |
| <jujur> | <kaku> | <...> |
| <rapi> | <dingin> | <...> |

Kalau brand ini orang: <satu kalimat sosok>. — sumber: <...>

## 4. Logo

| Versi | File | Pakai di |
|---|---|---|
| Utama | `../assets/logo/Logo_Main_v1.0.png` | Latar terang (`--color-bg`) |
| Putih / negatif | <path, atau "belum ada"> | Latar gelap atau `--color-primary` |
| Ikon / avatar | <path, atau "belum ada"> | Foto profil sosmed, favicon, watermark kecil |

Aturan:
- Ruang aman minimal <tinggi huruf pertama logo> di semua sisi.
- Ukuran minimum <24 px tinggi di layar / 15 mm di cetak>.
- Jangan di-stretch, diputar, diberi bayangan/outline/gradient, atau diganti warnanya di luar versi di atas.
- Di atas foto ramai: pakai panel polos atau versi putih di area gelap.
- Logo tidak pernah digenerate AI. Selalu tempel file asli.

Sumber: <file logo asli di 0_Source/ / [ASUMSI] wordmark sementara>

## 5. Palet

| Peran | Nama | HEX | Token | Sumber |
|---|---|---|---|---|
| Latar utama | <putih hangat> | <HEX> | `--color-bg` | <...> |
| Permukaan / panel | <krem> | <HEX> | `--color-surface` | <...> |
| Teks utama | <arang> | <HEX> | `--color-text` | <...> |
| Teks sekunder | <abu tua> | <HEX> | `--color-text-muted` | <...> |
| Primary (warna brand) | <nama> | <HEX> | `--color-primary` | <logo: extract_palette.py> |
| Teks di atas primary | <putih> | <HEX> | `--color-on-primary` | <...> |
| Aksen | <nama> | <HEX> | `--color-accent` | <...> |
| Netral foto 1 | <nama> | <HEX> | `--color-photo-1` | <...> |
| Netral foto 2 | <nama> | <HEX> | `--color-photo-2` | <...> |

Kontras (dari `check_kit.py`): teks/latar <rasio>:1 · teks/panel <rasio>:1 · teks di primary <rasio>:1. Minimal 4.5:1 untuk teks biasa.

Aturan pakai:
- Proporsi kira-kira 60% latar, 30% panel/netral, 10% primary + aksen.
- Maksimal 2 warna kuat dalam satu komposisi.
- <aturan khusus brand, mis. "merah hanya untuk badge promo">

## 6. Tipografi

| Peran | Font | Weight | Sumber & lisensi | Cadangan |
|---|---|---|---|---|
| Headline / display | <Plus Jakarta Sans> | <800> | <Google Fonts, OFL: bebas komersial> | <system-ui, sans-serif> |
| Body | <Plus Jakarta Sans> | <400 / 600> | <...> | <system-ui, sans-serif> |
| Angka / label (opsional) | <...> | <...> | <...> | <...> |

Ukuran minimum di konten sosmed 1080 px lebar: headline 64–88 px, body 32 px, label 24 px.
Catatan lisensi: <font komersial milik brand hanya dipakai kalau pemilik punya lisensinya; file font tidak dibagikan ke luar>.

## 7. Bentuk & elemen

- Sudut: <membulat 16 px untuk kartu, pill untuk tombol / kotak tegas>
- Elemen khas: <pill headline / garis putus-putus / stiker / tidak ada>
- Ikon: <garis 2 px, sudut membulat / isi penuh>

## 8. Arah foto (ringkas)

<cahaya, latar, suasana, subjek>. Detail dan prompt: `../02-image-generation/image-generation-brandkit.md`.

## 9. Do / Don't

| Do | Don't |
|---|---|
| <...> | <...> |
| <...> | <...> |

## 10. Pertanyaan terbuka untuk pemilik

- <hal yang belum jelas, satu baris per pertanyaan>
