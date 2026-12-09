---
name: brand-kit-builder
description: "Bangun brand kit lengkap untuk pemilik usaha kecil dari bahan apa pun: brandkit lama, logo, website atau Instagram, foto produk, atau belum punya brand sama sekali. Cek isi 0_Source, ekstrak warna dari logo/foto dan token dari website dengan script Python, tanya seminimal mungkin dengan jawaban default, tandai yang belum bersumber sebagai ASUMSI, lalu tulis 1_Brand/Brand_Kit_vX.Y (guidelines, image generation, video, copywriting, brand-tokens.css, aset) plus Brand Profile untuk sesi gambar dan video, dengan QC kontras, sumber klaim, logo, dan persetujuan pemilik. Pakai saat user bilang bikin brandkit, brand kit, brand guideline, onboarding brand, rapikan brandkit, warna brand, palet, font brand, logo, cuma punya logo, belum punya brand, atau saat 1_Brand masih kosong sebelum sesi gambar/video."
license: MIT
metadata:
  version: 1.0.0
  works-with: studio-setup, brandkit, copywriting, image-generation, video-animation
---

# Brand Kit Builder

Skill ini mengubah apa pun yang dimiliki pemilik usaha (brandkit lama, logo, website, foto produk, atau tidak ada apa-apa) jadi **brand kit yang siap pakai**: satu folder berisi panduan brand, kit untuk image generation, kit untuk video, panduan copy, token warna/font, dan salinan aset. Dari kit itu kamu menulis **Brand Profile** satu halaman yang dibaca sesi gambar (`image-generation`) dan sesi video (`video-animation`) tanpa perlu diubah.

Bahasa ke user: Indonesia santai dan jelas. Prompt gambar (STYLE BLOCK, resep) tetap bahasa Inggris. Jalan di Codex maupun Claude Code: yang dibutuhkan hanya membaca file, menjalankan Python, dan (kalau ada) tool browser/web fetch.

## Aturan main

- `0_Source/` hanya dibaca. Aset yang dipakai **disalin** ke kit dengan nama berversi; aslinya tidak diubah, dipindah, atau dihapus.
- Setiap baris di kit punya `sumber:` (file, URL + tanggal akses, atau jawaban pemilik + tanggal) **atau** tanda `[ASUMSI]`. Tidak ada angka, sertifikat, atau klaim yang dikarang.
- Default boleh dan dianjurkan supaya cepat, tapi selalu bertanda `[ASUMSI]` sampai pemilik setuju.
- Tanda `[ASUMSI]` tidak pernah ditaruh di dalam blok kode (STYLE BLOCK, NEGATIVE BLOCK, resep), karena blok itu ditempel apa adanya ke prompt. Taruh di baris `Status:` di bawah blok.
- Versi: selama DRAFT, file boleh diedit langsung. Setelah FINAL, perubahan = folder baru `Brand_Kit_v1.1/` dan profile baru `Brand_Profile_v1.1.md`. Jangan menimpa versi yang sudah final.
- Minta izin sebelum mengunduh file dari internet (sebut URL-nya). Jangan login ke akun apa pun atas nama pemilik.
- Jangan pernah meminta, menulis, atau menyimpan password, API key, atau token. Voice-over cukup nama dan ID voice.
- Logo final tidak dibuat AI di skill ini. Belum punya logo? Pakai wordmark teks sementara bertanda `[ASUMSI]` (lihat §4) dan tawarkan desain logo sebagai pekerjaan terpisah.

## Lokasi script

```bash
# Codex
BKB="${CODEX_HOME:-$HOME/.codex}/skills/brand-kit-builder"
# Claude Code
BKB="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/brand-kit-builder"
```

Windows PowerShell: `$BKB = "$env:USERPROFILE\.codex\skills\brand-kit-builder"` (Claude: `.claude`), lalu `py "$BKB\scripts\extract_palette.py" ...`.
Dipasang sebagai plugin Codex? Folder yang sama ada di `~/.codex/plugins/cache/manse-currated-skills/content-studio/<versi>/skills/brand-kit-builder/`.

| Script | Fungsi |
|---|---|
| `scripts/extract_palette.py` | Warna dominan dari logo/foto produk → HEX + porsi %, kontras, saran peran. Pillow opsional (tanpa Pillow: PNG dan SVG saja). |
| `scripts/extract_site_tokens.py` | Baca satu halaman publik: warna CSS, variabel warna, font, Google Fonts, kandidat logo, og:image, deskripsi, tautan sosial. |
| `scripts/check_kit.py` | QC gate kit + kalkulator kontras WCAG (`--contrast FG BG --suggest`). |

Script tidak mengubah file input dan tidak pernah menulis ke `0_Source/`; yang ditulis hanya laporan `--json` kalau diminta.

## Alur

1. Lihat bahan → 2. Ekstrak → 3. Isi celah (pertanyaan minimal) → 4. Tulis kit → 5. Tulis Brand Profile → 6. Visual opsional → 7. QC + persetujuan pemilik → 8. Laporan dan hand-off.

Tunjukkan hasil tiap langkah singkat saja. Titik tunggu wajib hanya dua: jawaban pertanyaan (langkah 3) dan persetujuan `[ASUMSI]` (langkah 7).

## 1. Lihat bahan dulu

Daftar semua file di `0_Source/` (pakai tool file agent, atau `python3 -c "import pathlib;[print(p) for p in sorted(pathlib.Path('0_Source').rglob('*')) if p.is_file()]"`). Cek juga `1_Brand/` untuk kit/profile versi lama. Kelompokkan:

| Jenis | Ciri |
|---|---|
| Brandkit lama | folder dengan README, `*guideline*`, `brand*.md/.pdf`, `*token*.css`, folder `fonts/` |
| Logo | nama berisi `logo`, `wordmark`, `mark`, `icon`, `lambang`; file `.svg`; PNG transparan kecil |
| Foto produk / packshot | `packshot`, `product`, `produk`, `sku`, `katalog`, nama varian; JPG/PNG/WebP |
| Font | `.otf`, `.ttf`, `.woff`, `.woff2` |
| Dokumen | `.pdf`, `.docx`, `.pptx` (company profile, katalog, sertifikat) |
| Lainnya | video, screenshot sosmed, reference gaya |

Link website/Instagram bisa datang dari pesan user atau dari dokumen di `0_Source/`.

Pilih jalur dan tunjukkan **Peta bahan** (tabel: bahan → akan dipakai untuk apa → yang kurang):

| Jalur | Kapan | Inti kerja |
|---|---|---|
| **A. Normalisasi** | Sudah ada brandkit/guideline | Petakan isinya ke struktur kit, salin aset, isi celah dari ekstraksi. Jangan menulis ulang suara brand mereka. |
| **B. Lengkapi** | Ada sebagian (logo, website, foto) | Ekstrak warna/font/identitas produk, lalu tanya hanya yang tidak bisa disimpulkan. |
| **C. Mulai dari nol** | Tidak ada apa-apa, atau latihan | Wawancara singkat (6 pertanyaan berdefault) → starter kit. Latihan tanpa brand: pakai nama "Demo Brand". |

## 2. Ekstrak

**Warna dari logo dan foto produk**

```bash
python3 "$BKB/scripts/extract_palette.py" 0_Source/logo.png 0_Source/packshot-1.jpg --json 1_Brand/_research/palette.json
```

- Latar putih/hitam dan piksel transparan diabaikan (pakai `--keep-bg` kalau logonya memang hitam/putih). Logo versi putih otomatis dihitung ulang.
- Gradasi tepi logo digabung, jadi logo satu warna keluar sebagai satu HEX persis (mis. logo terracotta keluar `#B34E33` 100%).
- Butuh Pillow untuk JPEG/WebP. Kalau belum ada, script memberi perintah pasangnya; minta izin user dulu, atau simpan ulang gambar sebagai PNG.

**Token dari website**

```bash
python3 "$BKB/scripts/extract_site_tokens.py" https://namabrand.com --json 1_Brand/_research/site.json
```

- Membaca satu halaman + maksimal 5 CSS dari situs yang sama (atau CDN toko online seperti Shopify/Wix). CSS di domain lain hanya didaftar; tambah `--any-origin` kalau perlu.
- Di Codex, akses internet bisa perlu izin sandbox. Kalau situs menolak (403), butuh JavaScript, atau berupa Instagram/TikTok/marketplace: pakai tool browser kalau ada, atau minta pemilik mengirim logo + 6–9 screenshot postingan terbaik, lalu jalankan `extract_palette.py` pada screenshot itu. Jangan login.
- Variabel CSS bernama `--color-brand`, `--primary`, `--accent` adalah petunjuk terkuat. Warna web paling sering biasanya teks/latar. Tema bawaan platform (Shopify, Wix) bisa bukan warna brand.
- Kandidat logo di hasil script belum diunduh. Mau dipakai? Minta izin, unduh ke `1_Brand/_research/`, cek dengan mata, baru salin ke kit.

**Dokumen dan gambar**

- Baca panduan lama (MD/PDF/DOCX). PDF yang tidak bisa dibaca: minta pemilik menyebut halaman penting atau kirim screenshot-nya.
- Lihat setiap logo dan packshot dengan mata (Codex: `view_image`; Claude Code: buka file gambarnya). Catat per produk: bentuk dan bahan kemasan, warna tutup/label, teks label utama **persis**, varian/ukuran.
- Font: catat nama dan asal. Font Google Fonts (OFL) bebas dipakai komersial. Font komersial (mis. dari foundry berbayar) atau self-hosted di website: anggap lisensi belum jelas, tanya pemilik, dan siapkan padanan Google Fonts sebagai cadangan.

**Menentukan peran warna**

| Peran | Diambil dari | Syarat |
|---|---|---|
| `--color-primary` | warna dominan logo | kalau teks putih di atasnya ≥ 4.5:1, `--color-on-primary` putih; kalau tidak, teks gelap |
| `--color-accent` | warna kedua logo/kemasan, atau variabel `--accent` situs | maksimal satu aksen utama |
| `--color-bg`, `--color-surface` | latar website, netral terang dari packshot | terang dan tenang |
| `--color-text` | warna teks website, atau gelap netral | ≥ 4.5:1 di bg dan surface |
| `--color-photo-1/2` | netral dari packshot/foto | untuk backdrop di prompt |

Urutan kepercayaan kalau bertentangan: brandkit resmi > logo > packshot resmi > variabel CSS website > warna CSS paling sering > default kategori. Konflik yang penting (mis. logo merah, website biru) ditanyakan, bukan dipilih diam-diam.

Cek kontras cepat dan minta saran warna yang lolos:

```bash
python3 "$BKB/scripts/check_kit.py" --contrast "#7A9BB6" "#FFFFFF" "#FFFFFF" "#B34E33" --suggest
```

Rumusnya (WCAG 2.x): kontras = (L terang + 0.05) / (L gelap + 0.05), dengan L = 0.2126 R + 0.7152 G + 0.0722 B dari kanal sRGB yang sudah dilinierkan. Teks biasa minimal 4.5:1, teks besar/tebal minimal 3:1.

## 3. Isi celah: pertanyaan minimal

- Kirim **satu pesan**, pertanyaan bernomor, tiap pertanyaan dengan jawaban default yang sudah kamu isi dari bahan. Pemilik cukup menjawab "default semua" atau "2 ganti jadi ...".
- Jalur A: 0–2 pertanyaan (hanya konflik dan yang benar-benar kosong). Jalur B: maksimal 4. Jalur C: maksimal 6.
- Yang tidak dijawab tetap dipakai sebagai default bertanda `[ASUMSI]`.

Enam pertanyaan jalur C (sesuaikan default dengan jawaban sebelumnya dan tabel kategori di bawah):

1. **Nama brand dan jualan apa?** (satu kalimat, kisaran harga) · default: tidak ada, wajib dijawab (latihan: "Demo Brand, camilan rumahan Rp15–40 rb")
2. **Buat siapa?** · default dari kategori, mis. "ibu muda 25–40 di kota besar, belanja lewat Instagram dan Shopee"
3. **Tiga kata sifat brand, dan satu yang jangan sampai?** · default dari kategori
4. **Warna yang sudah dipakai, disuka, atau dihindari?** · default: palet kategori
5. **Contoh gaya foto/video yang disuka** (akun, brand lain, atau screenshot) · default: "foto produk terang, latar polos hangat, cahaya pagi"
6. **Fakta yang bisa dibuktikan?** (izin edar/sertifikat dengan nomor, bahan, ukuran, garansi, data penjualan) · default: "belum ada klaim; copy hanya memakai fakta yang terlihat di produk"

Tidak ada logo? Itu bukan pertanyaan tambahan: pakai wordmark teks sementara (§4) dan catat di "Pertanyaan terbuka".

**Starter per kategori** (semua `[ASUMSI]`; kontras teks/latar, teks di primary, dan teks di aksen sudah dicek ≥ 4.5:1):

| Kategori | Kepribadian | Latar / Teks / Primary / Aksen / Panel | Font display + body (Google Fonts, OFL) |
|---|---|---|---|
| Makanan & minuman rumahan | hangat, jujur, menggugah | `#FFF8EE` / `#2B1D14` / `#B23A12` / `#F2B84B` / `#F6EBDD` | Fraunces + Plus Jakarta Sans |
| Kopi & kafe | santai, hangat, teliti | `#F6F1EA` / `#241A14` / `#6F4E37` / `#C9A227` / `#EDE3D6` | DM Serif Display + DM Sans |
| Skincare & kecantikan | lembut, bersih, meyakinkan | `#FFFFFF` / `#2A2426` / `#8E5A63` / `#E8D5C4` / `#F7F0EB` | Playfair Display + Inter |
| Fashion | percaya diri, rapi, kekinian | `#FAFAF7` / `#111111` / `#111111` / `#E4572E` / `#EFEDE8` | Bricolage Grotesque + Inter |
| Anak & bayi | lembut, aman, ceria tenang | `#FFFDF8` / `#2A2A2A` / `#3F6E99` / `#F4A261` / `#EEF4F8` | Nunito + Plus Jakarta Sans |
| Kerajinan & handmade | personal, natural, teliti | `#F7F3EC` / `#2E2A24` / `#7A5C3E` / `#A3B18A` / `#ECE4D8` | Lora + Plus Jakarta Sans |
| Jasa & B2B | tenang, kompeten, jelas | `#FFFFFF` / `#14213D` / `#1D4ED8` / `#F59E0B` / `#F1F4F9` | Plus Jakarta Sans + Inter |
| Herbal & kesehatan | alami, tepercaya, sederhana | `#F8FAF5` / `#1E2B22` / `#2F6B4F` / `#D4A373` / `#EAF0E6` | Outfit + Plus Jakarta Sans |
| Teknologi & aplikasi | cepat, jelas, ramah | `#FFFFFF` / `#0F172A` / `#0F766E` / `#FB923C` / `#F1F5F9` | Space Grotesk + Inter |

Teks di atas primary: putih. Teks di atas aksen: warna teks. Plus Jakarta Sans dibuat studio Indonesia (Tokotype), pilihan aman untuk brand lokal.

## 4. Tulis kit

Buat `1_Brand/Brand_Kit_v1.0/` dari template (folder sudah ada dan FINAL? pakai versi berikutnya):

```bash
cp -R "$BKB/templates/brand-kit" 1_Brand/Brand_Kit_v1.0
```

Windows: `Copy-Item -Recurse "$BKB\templates\brand-kit" 1_Brand\Brand_Kit_v1.0`. Bahan kerja mentah (JSON ekstraksi, unduhan) taruh di `1_Brand/_research/`, bukan di root studio.

Struktur hasil:

```
1_Brand/
├── Brand_Kit_v1.0/
│   ├── README.md                         index, sumber, aset + sha256, status, riwayat versi
│   ├── 01-general/brand-guidelines.md    positioning, audiens, kepribadian, logo, palet, tipografi, do/don't
│   ├── 01-general/brand-board.html       board visual opsional (membaca brand-tokens.css)
│   ├── 02-image-generation/image-generation-brandkit.md   STYLE BLOCK, NEGATIVE BLOCK, produk per SKU, komposisi, resep
│   ├── 03-video/video-brandkit.md        gerak, caption, safe zone, musik, voice-over, end card
│   ├── 04-copywriting/copy-voice.md      nada, kata, CTA, whitelist klaim + sumber, klaim ditolak + bukti pembuka
│   └── assets/
│       ├── brand-tokens.css              CSS variables (peran warna, font, radius, safe zone)
│       ├── logo/Logo_Main_v1.0.png       salinan bernama versi
│       ├── packshots/Packshot_<Nama>_v1.0.jpg
│       └── fonts/                        file font + lisensinya (untuk Remotion dan HTML)
├── Brand_Profile_v1.0.md                 ringkasan untuk sesi gambar & video
└── _research/                            hasil ekstraksi, unduhan (bahan kerja)
```

Isi berurutan, ganti semua `<isian>` template:

1. **Aset.** Salin logo dan packshot dengan nama `Topic_Name_vX.Y.ext` (mis. `Logo_Main_v1.0.png`, `Logo_White_v1.0.png`, `Packshot_Gentle_Wash_v1.0.jpg`). Catat asal tiap file di README.
   **Font:** sesi video (Remotion) butuh file font, bukan hanya namanya. Font Google Fonts (OFL) boleh disalin: dengan izin pemilik, unduh `.ttf`/`.woff2` dari halaman Google Fonts atau repo resmi `github.com/google/fonts`, simpan ke `assets/fonts/` bersama `OFL.txt`. Font komersial hanya disalin kalau pemilik memegang lisensinya. Tidak boleh mengunduh? Tulis nama font saja; sesi video memakai cadangan sistem.
2. **brand-tokens.css.** Ganti starter netral dengan warna brand (`--brand-*` bernama sendiri), petakan ke token peran (`--color-*`, `--caption-*`), font, radius. Komentar `/* sumber: ... */` atau `/* [ASUMSI] */` per baris. Nama token peran jangan diubah: `check_kit.py` dan board membacanya.
3. **01-general.** Positioning satu kalimat, audiens, kepribadian (Kami / Tapi bukan), logo dan aturannya, palet dengan peran + HEX + sumber, tipografi + lisensi, do/don't, pertanyaan terbuka.
4. **02-image-generation.** STYLE BLOCK dan NEGATIVE BLOCK dalam bahasa Inggris, HEX sama persis dengan token. NEGATIVE BLOCK berisi gaya yang bertentangan dengan kepribadian brand. Tabel identitas produk per SKU dari packshot (teks label persis). Hindari kata generik seperti "stunning", "8k", "masterpiece": ganti dengan arahan cahaya, material, dan komposisi yang spesifik.
5. **03-video.** Format, gerak yang cocok dengan kepribadian, caption (font, ukuran, warna dari token), safe zone 1080×1920 (x 120–950, y 246–1620), musik berlisensi atau tanpa musik, voice-over (nama + ID saja kalau pemilik punya), end card dengan CTA dari copy.
6. **04-copywriting.** Nada, sapaan, kata pakai/hindari, CTA persis, whitelist klaim (setiap klaim satu baris dengan sumber), klaim yang belum boleh + bukti yang membukanya. Detail menulis copy ikuti skill `copywriting`.
7. **README.** Jalur, tabel sumber (file, URL + tanggal akses, jawaban pemilik + tanggal), tabel aset, `Status: DRAFT`, riwayat versi.

**Jalur A (normalisasi):** pertahankan nama token, istilah, dan STYLE BLOCK asli kalau sudah ada (salin persis, sebut sumbernya). Perintah atau mesin gambar lain di kit lama (CLI, API, model tertentu) tidak dibawa ke kit; studio memakai `image_gen`. Cukup catat di README bahwa bagian itu tidak dipakai.

**Tanpa logo:** buat `assets/logo/Logo_Wordmark_v1.0.svg` berisi nama brand dalam font display dan `--color-primary` (elemen `<text>` sederhana), tandai `[ASUMSI] wordmark sementara` di guidelines, dan tawarkan desain logo (skill `brandkit`) sebagai langkah terpisah.

## 5. Brand Profile

Tulis `1_Brand/Brand_Profile_v1.0.md` dari template skill `studio-setup` (`$BKB/../studio-setup/templates/Brand_Profile_Template.md`). Sudah ada profile versi itu? Pakai versi berikutnya (`v1.1`), jangan menimpa. Judul dan nomor bagian (1–10) **tidak diubah**, karena sesi gambar dan video mencarinya.

| Bagian profile | Diambil dari kit |
|---|---|
| Baris sumber di atas | `Sumber utama: 1_Brand/Brand_Kit_v1.0/` (disusun dari `0_Source/...`) |
| 1 Brand dalam satu kalimat | 01-general §1 |
| 2 Produk | 02-image-generation §5 (path packshot di kit) |
| 3 Palet | 01-general §5 + aturan pakai |
| 4 STYLE BLOCK, 5 NEGATIVE BLOCK | 02-image-generation §3–4, **salin persis** |
| 6 Tipografi & logo | 01-general §4 dan §6, plus path file font di `assets/fonts/` |
| 7 Klaim | 04-copywriting §6, tiap baris `- klaim — sumber: ...` |
| 8 Suara & copy | 04-copywriting §2–4 + voice-over dari 03-video §6 |
| 9 Video | 03-video §1, §2, §5 |
| 10 Yang belum jelas | semua `[ASUMSI]` yang belum disetujui + pertanyaan terbuka |

Path di profile ditulis relatif ke root studio (mis. `1_Brand/Brand_Kit_v1.0/assets/packshots/Packshot_Gentle_Wash_v1.0.jpg`).

## 6. Visual opsional

- **Brand board gambar (Codex):** pakai skill `brandkit` dengan palet HEX, font, kepribadian, dan logo asli sebagai reference (`view_image`). Simpan hasil pilihan ke `01-general/Brand_Board_v1.0.png`. Board ini mood board, bukan sumber aset: logo di dalamnya bisa tidak persis.
- **Brand board HTML (Codex atau Claude):** isi objek `BOARD` di `01-general/brand-board.html` dari kit (nama, positioning, headline, CTA, kepribadian, path logo/packshot). Warna dan font dibaca otomatis dari `brand-tokens.css`. Buka di browser; screenshot kalau tool browser tersedia.
- **Packshot kurang bagus** (latar ramai, miring, buram, terlalu kecil): jangan diedit di sini. Tulis `1_Brand/Asset_Request_Packshot_v1.0.md` dan minta pemilik menempelkannya ke sesi Image Generation:

```
# Asset Request — Packshot v1.0 (dari brand-kit-builder)
Taruh hasil di 2_Image_Generation/99_Output/1_Clean_Scenes/ dan catat di Handoff_Log.md.

| # | Produk | Sumber packshot | Yang dibutuhkan | Ukuran | Wajib tetap |
|---|---|---|---|---|---|
| 1 | <nama> | 1_Brand/Brand_Kit_v1.0/assets/packshots/<file> | cutout latar transparan, tegak, tanpa bayangan | 1024x1536 | bentuk, warna, teks label persis |
```

Setelah hasilnya disetujui, salin ke kit versi berikutnya (`Packshot_<Nama>_v1.1.png`).

## 7. QC gate dan persetujuan pemilik

```bash
python3 "$BKB/scripts/check_kit.py" 1_Brand/Brand_Kit_v1.0
```

Script mengecek: lokasi dan versi folder, file wajib, sisa isian template, kontras token (teks/latar, teks/panel, teks sekunder, teks di primary/aksen, caption video), file logo ada, semua path yang disebut ada, setiap klaim bersumber (kit + profile §7), STYLE BLOCK tidak memakai kata dari NEGATIVE BLOCK dan HEX-nya ada di token, STYLE BLOCK profile sama dengan kit, tidak ada API key/password, dan daftar `[ASUMSI]` yang belum disetujui. Tabel aset + sha256 di outputnya disalin ke README.

Lalu cek manual:
- [ ] Buka setiap file logo dan packshot di kit: benar file resmi, tidak terpotong, versi warnanya sesuai.
- [ ] Baca STYLE BLOCK dan NEGATIVE BLOCK sambil melihat kepribadian brand: tidak ada yang bertentangan.
- [ ] Teks label di tabel produk sama persis dengan packshot.

**Persetujuan:** kirim daftar `[ASUMSI]` ke pemilik, dikelompokkan (Warna & font · Gaya foto/video · Suara & CTA · Lainnya), masing-masing satu baris dengan nilainya. Pemilik menjawab "setuju semua" atau per nomor. Yang disetujui diganti `[DISETUJUI YYYY-MM-DD]`; yang diubah ditulis ulang dengan `sumber: jawaban pemilik YYYY-MM-DD`. Jalankan `check_kit.py` lagi sampai verdict **SIAP FINAL**, lalu ubah README ke `Status: FINAL` dan isi riwayat versi.

Verdict `DRAFT` (hanya tinggal `[ASUMSI]`) sudah boleh dipakai sesi gambar/video untuk mencoba; sebutkan itu ke pemilik.

## 8. Laporan ke user

```
## Brand Kit <Nama Brand> v1.0 (DRAFT/FINAL)
| Bagian | Status | Bukti |
|---|---|---|
| Bahan | logo PNG, 2 packshot, website | Peta bahan |
| Palet | primary #B34E33 (logo), teks/latar 15.2:1 | check_kit.py |
| Kit | 6 file + 3 aset | 1_Brand/Brand_Kit_v1.0/ |
| Brand Profile | 1_Brand/Brand_Profile_v1.0.md | path |
| QC | DRAFT: 7 [ASUMSI] menunggu kamu | check_kit.py |

Perlu keputusanmu: <daftar [ASUMSI] berkelompok>
Langkah berikutnya: buka sesi baru di 2_Image_Generation (Prompt 2) atau 3_Video_Animation (Prompt 3).
```

## Larangan

- Menulis, mengganti nama, atau menghapus apa pun di `0_Source/`.
- Menimpa kit atau profile yang sudah FINAL.
- Klaim tanpa sumber, angka karangan, atau menulis "halal", "BPOM", "terbukti", "nomor 1" tanpa bukti di whitelist.
- Menyalin isi brandkit pihak lain ke brand ini, atau menyalin logo/aset milik brand lain.
- Login, meminta password, atau menyimpan API key/token di file mana pun.
- Mengunduh dari internet tanpa izin, atau memakai API/layanan berbayar tanpa persetujuan.
- Memperbaiki packshot sendiri di sini; itu tugas sesi gambar lewat Asset Request.
- Melaporkan "selesai" tanpa output `check_kit.py`.
