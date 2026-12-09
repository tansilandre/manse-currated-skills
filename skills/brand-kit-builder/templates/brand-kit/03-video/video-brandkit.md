# <Nama Brand> — Video Kit v1.0

Untuk sesi `3_Video_Animation` (Remotion, di Codex atau Claude Code). Warna dan font diambil dari `../assets/brand-tokens.css`; jangan hardcode HEX di komponen.

## 1. Format utama

| Platform | Ukuran | Durasi | fps | Sumber |
|---|---|---|---|---|
| <Reels / TikTok / Shorts> | 1080x1920 (9:16) | <15–30 s> | 30 | <...> |
| <Feed (opsional)> | <1080x1350 (4:5)> | <...> | 30 | <...> |

Isi `BRAND` di starter Remotion (`src/shots.ts`) dari tabel ini:

| `BRAND` | Nilai | Dari |
|---|---|---|
| `background` | <HEX> | `--color-bg` atau `--color-surface` |
| `text` | <HEX> | `--color-text` |
| `accent` | <HEX> | `--color-primary` (atau `--color-accent`) |
| `fontFile` | <`../assets/fonts/NamaFont.ttf`, atau "-" kalau belum ada file> | 01-general §6 |
| `fontFamily` | <"Nama Font, system-ui, sans-serif"> | `--font-display` |

## 2. Gaya gerak

| Hal | Aturan | Sumber |
|---|---|---|
| Kepribadian gerak | <tenang & lembut / cepat & tegas / ceria> | <...> |
| Masuk elemen | <spring lembut, 12–18 frame; teks naik 20 px + fade> | <...> |
| Kamera di gambar diam | <push-in 100→106% sepanjang shot> | <...> |
| Transisi | <cross-fade 6–8 frame; hard cut di beat> | <...> |
| Ritme potong | <1 shot tiap 1,5–3 detik> | <...> |
| Dilarang | <glitch, spin 3D, zoom blur, efek kilat> | <...> |

## 3. Caption & teks layar

| Hal | Nilai | Token |
|---|---|---|
| Font | <nama> weight <800> | `--font-display` |
| Ukuran | <64–80 px>, maks 2 baris, 2–4 kata per tampil | - |
| Warna teks | <HEX> | `--caption-text` |
| Kotak / latar caption | <HEX, opacity 85%> atau outline 6 px | `--caption-bg` |
| Kata kunci disorot | <HEX> | `--caption-highlight` |
| Posisi | <sepertiga bawah, di dalam safe zone (y 1300–1620)> | - |

Kontras caption (dari `check_kit.py`): <rasio>:1. Teks di atas video selalu pakai kotak atau outline.

## 4. Safe zone (1080x1920)

- Elemen diam (teks, logo, produk): x 120–950, y 246–1620 (sama dengan skill `remotion-video-build`).
- Atas 0–246: nama akun dan UI aplikasi. Bawah 1620–1920: caption bawaan dan tombol. Kanan 950–1080: ikon like/share.
- Logo di video: <pojok kiri atas di dalam safe zone, tinggi 60–80 px / hanya di end card>.

## 5. Musik & suara

| Hal | Aturan | Sumber |
|---|---|---|
| Mood musik | <akustik hangat, 90–110 BPM> | <...> |
| Hindari | <lagu populer tanpa lisensi, EDM keras> | <...> |
| Sumber musik | <library berlisensi milik pemilik / tanpa musik> | <...> |
| SFX | <whoosh lembut, pop kecil; maksimal 1 per beat> | <...> |
| Loudness | sekitar −18 LUFS (−14 kalau diminta), true peak ≤ −1 dBTP | `video_gate.py` |

## 6. Voice-over (opsional)

| Hal | Isi |
|---|---|
| Ada voice-over? | <tidak ada / rekaman pemilik / voice AI> |
| Penyedia | <nama penyedia, atau "-"> |
| Nama voice | <nama, atau "-"> |
| Voice ID | <ID saja, atau "-"> |
| Gaya bicara | <santai hangat, tempo sedang> |
| Cara baca nama brand | <"..."> |

Hanya nama dan ID voice yang dicatat di sini. Kunci akses layanan disimpan pemilik di layanannya sendiri, tidak pernah di kit.

## 7. End card

- Durasi <1,5–2 s>, latar `--color-primary` atau `--color-bg`.
- Isi: logo asli (versi yang cocok dengan latar), satu CTA dari `../04-copywriting/copy-voice.md` §5, dan <handle / URL / nama toko>.
- Teks end card: "<CTA persis>"

## 8. Do / Don't

| Do | Don't |
|---|---|
| <...> | <...> |
