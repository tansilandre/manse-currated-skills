# Google Flow — klip AI dari start frame

Diuji 2026-12-09 di proyek Dermally (UI Flow versi Desember 2026): 5 shot × 2 versi di 360p, total 38 credit, lalu dirangkai di Scenes. UI Flow sering berubah. Kalau tombol, model, atau harga di layar beda dari catatan ini, ikuti yang ada di layar dan sebutkan bedanya di laporan.

## Kapan pakai

Pakai Flow untuk shot yang butuh gerak nyata yang tidak bisa dibuat dari gambar diam: busa mengalir, tangan menekan pump, kamera bergerak di sekitar produk. Remotion tetap dipakai untuk merangkai klip, teks layar, logo, klaim, musik, dan QC akhir.

Prinsipnya: **Flow menganimasikan gambar yang sudah kita kontrol.** Pakai mode **Frames** dengan start frame yang sudah berisi produk asli dari sesi gambar. Kalau produk dikarang dari teks saja, bentuk dan labelnya akan berubah dan tidak bisa dipakai untuk iklan.

## 1. Siapkan bahan (sebelum membuka Flow)

| Bahan | Isi | Simpan di |
|---|---|---|
| Referensi produk | Foto produk bersih per SKU: depan, 3/4, samping, belakang, close-up tutup/pump. Latar polos putih, minimal 1500 px. Packshot iklan jadi (ada teks, logo besar, foto lain) **bukan** referensi yang baik. | salinan di `3_Assets/1_From_Image/` (asli tetap di `../0_Source/` atau `../2_Image_Generation/99_Output/`) |
| Start frame | Satu gambar 9:16 (1080×1920) per shot. Produk sudah ada di dalam frame, sepertiga atas kosong untuk headline. Shot tekstur boleh tanpa produk. | `3_Assets/1_From_Image/` |
| Prompt | Satu prompt per shot + durasi | `2_Script/Flow_Prompts_<Nama>_vX.Y.md` |

Start frame dari gambar 2:3 (1024×1536): crop ke 9:16 (lebar 864), geser jendela crop supaya produk tidak terpotong, lalu besarkan ke 1080×1920:
```bash
ffmpeg -i Hero_v1.0.png -vf "crop=864:1536:100:0,scale=1080:1920:flags=lanczos" S5_Hero_Start_v1.0.png
```
(`100` = posisi x kiri crop; atur per gambar, cek hasilnya.) Gambar baru yang dibutuhkan: tulis Asset Request dengan jenis "start frame 9:16, produk di frame, sepertiga atas kosong".

Shot list: 4–5 shot × 3–5 detik, total ±19 detik, lalu dipangkas jadi 15 detik di edit. Contoh yang sudah diuji:

| # | Shot | Durasi | Start frame | Gerak |
|---|---|---|---|---|
| S1 | Hook tekstur busa | 3 s | macro busa (tanpa produk) | push-in sangat pelan |
| S2 | Pump ke telapak tangan | 4 s | botol + dua tangan | kamera diam, busa mengalir |
| S3 | Momen mandi | 5 s | tangan ibu + punggung bayi + botol | busa diusap, fokus pindah ke botol |
| S4 | Lotion + tube | 3 s | tube + oles lotion | geser pelan ke samping |
| S5 | Hero penutup | 4 s | botol di rak, atas kosong | push-in pelan |

## 2. Template prompt (bahasa Inggris)

```text
Camera: <gerak kamera, pelan>, vertical 9:16.
Action: <satu aksi saja: apa yang bergerak>.
Product: keep the <produk> exactly as in the first frame: <bentuk, warna tutup, ilustrasi, tata letak label>. Do not redraw, rotate or reshape it.
Scene: <tempat>, <cahaya>, <mood>, <nama warna palet>.
Avoid: on-screen text, subtitles, logos, watermarks<, faces / no face>.
```

Tips dari uji coba:
- Satu aksi per shot. Kamera pelan.
- Kalau start frame sudah di tengah aksi (busa sudah keluar dari pump), tulis prompt yang **melanjutkan** gerak itu, jangan mengulang dari awal.
- Tangan: tulis "hands only, no face". Anak/bayi: "seen from behind, no face visible" kalau Brand Profile melarang wajah anak.
- Prompt yang dipakai di Dermally ada di contoh berikut:
  ```text
  Close-up, locked-off camera. Soft white foam keeps flowing gently from the light blue pump nozzle into the woman's open palm, then her fingertips slowly lift off the pump and the foam settles in her palm. The bottle stays upright and still; its shape, colours and label stay exactly as in the first frame. Soft morning daylight, powder blue wall, sand beige pedestal. Hands only, no face. No on-screen text, subtitles, logos or watermarks.
  ```

## 3. Setting Flow

| Setting | Pilih | Kenapa |
|---|---|---|
| Jenis | Video → **Frames** | start frame mengunci tampilan produk |
| Rasio | 9:16 | sesuai Reels/TikTok |
| Model | Omni 1.2 Flash | saat diuji hanya model ini yang punya 360p (pilihan lain: Veo 3.1 Lite) |
| Resolusi | **360p** untuk draft | 1 credit per detik per versi; 720p = 3 credit per detik |
| Length | sesuai shot (3–15 detik) | bayar per detik, jadi jangan lebih panjang dari yang dipakai |
| Output | x2 | dua versi untuk dipilih, masih murah |
| Flow agent (tombol di sebelah kirim) | mati | kalau nyala, prompt ditulis ulang |

**Talking head (orang bicara ke kamera):** pakai **Veo 3.1 Lite**. Saat diuji: hanya 720p, 8 detik, 10 credit per take (x2 = 20), dan Veo membuat suara bicara bahasa Indonesia dengan lip-sync sendiri. Tulis angka di prompt seperti diucapkan ("pH lima koma lima"); caption tetap menulis "pH 5,5". Transkrip otomatis sering salah menulis nama brand (uji coba: "Dermally" ditulis "Dermoly"/"Dermaly", padahal pengucapannya diterima pemilik brand). Jadi koreksi nama di caption, dan minta user sendiri yang mendengarkan pengucapan sebelum memilih take.

**Budget:** sebelum generate apa pun, minta user menyebut batas credit. Menu setting menampilkan "Generating will use N credits"; cek angka itu tiap shot, jumlahkan, dan berhenti sebelum melewati batas. Contoh Dermally: (3+4+5+3+4) detik × 2 versi = 38 credit.

## 4. Generate per shot

1. Upload semua start frame sekali: tombol **+** (kanan atas) → **Upload**, atau drag file ke halaman Flow.
2. Klik slot **Start** → ketik nama file di kotak cari → pilih → **Add to prompt**.
3. Klik pill setting (mis. "Video · 360p · 3s · x2") → atur **Length** dan **x2** → tutup (Esc).
4. Tempel prompt → kirim. Setelah kirim, slot Start dan prompt kosong lagi, jadi ulangi langkah 2–4 untuk shot berikutnya. Beberapa shot boleh antre bersamaan; satu shot selesai sekitar 1–2 menit.
5. Flow memberi judul otomatis ke klip (mis. "Lotion tube on surface"). Catat pasangan judul ↔ nomor shot.

Agent yang punya browser tool (mis. Claude in Chrome) boleh menjalankan langkah ini di tab Flow milik user. Dialog pilih file dari OS tidak bisa disentuh agent: pakai fitur upload file dari browser tool ke input file Flow, atau minta user upload start frame sekali lalu lanjutkan. Tanpa browser tool: siapkan semua bahan + prompt, lalu pandu user langkah demi langkah.

## 5. QC klip (sebelum memilih)

Buka tiap versi dan lihat awal, tengah, akhir. Tolak kalau:
- bentuk botol, warna tutup, ilustrasi, atau tata letak label berubah
- muncul wajah yang dilarang Brand Profile
- muncul teks, caption, atau watermark
- tangan berjari lebih atau meleleh

Di 360p logo besar biasanya aman, tetapi **teks kecil di label jadi blur atau salah eja** (di uji coba: "Daily Gestle Wash"). Upscale tidak memperbaikinya. Untuk close-up produk dan end card, tempel cutout/packshot asli di Remotion di atas klip, atau pakai gambar diam.

Shot gagal: ubah satu hal di prompt, generate ulang shot itu saja di 360p.

## 6. Rangkai di Scenes (untuk review cepat)

1. **+** (kanan atas) → **New scene** → atur rasio ke 9:16 (tombol di kiri layar).
2. Klik **+** di timeline → pilih klip → **Add media**.
3. Klip berikutnya: klik klip terakhir di timeline sampai muncul **+** di ujungnya → **+** → **Add clip**. Jangan pilih **Extend**: itu membuat klip baru dan memakai credit.
4. Ganti nama scene: klik kanan kartunya di daftar Scenes → Rename.

Ikon download di editor Scene langsung mengekspor mp4 tanpa menu, di resolusi klip (360p). Itu download file: minta izin user dulu.

## 7. Upscale dan ambil klip

- Upscale 720p ada di **tiap klip**: klik kanan klip → **Download** → **720p Upscaled** (pilihan lain: 270p GIF, 360p original). Saat diuji menu ini tidak menampilkan biaya credit. Scenes **tidak** punya tombol upscale, jadi tips "upscale satu scene sekaligus" tidak berlaku di UI ini.
- Upscale hanya versi yang dipilih user. Setiap download perlu izin user.
- Simpan ke `3_Assets/4_AI_Clips/<Nama>_S<n>_v<k>_720p.mp4` (folder baru, jangan timpa file lama). Catat di `3_Assets/Assets_Log.md`: Flow, model, resolusi, prompt, credit, tanggal, sha256.

## 8. Masuk ke Remotion

Diuji 2026-12-09 dengan klip talking head Veo (720x1280, 24 fps, 7,9 s): transkrip ElevenLabs → komposisi `Footage` (caption per kata, B-roll packshot asli saat nama produk diucapkan, musik tipis) → render 1080x1920 → `video_gate.py`. Audio Veo keras (−14,6 LUFS, true peak −0,7), jadi gate GAGAL sampai dimaster dengan `master_audio.py` (−17,8 LUFS, LOLOS).
Diuji juga 2026-12-09 dengan 5 shot produk (scene Flow 360p, 19 s): suara AI dibisukan (`footageVolume: 0`), 5 `cuts` dipangkas ke 15 s, 4 baris VO + musik ElevenLabs, packshot asli sebagai B-roll di shot terakhir → render 1080x1920 → −20,2 LUFS (GAGAL) → `master_audio.py` → −18,0 LUFS, LOLOS. Klip 360p yang dibesarkan ke 1080x1920 terlihat lembut tapi masih layak untuk draft; untuk final, upscale 720p dulu.
- Talking head: `elevenlabs_audio.py stt` untuk timing kata, koreksi nama brand di caption, B-roll packshot asli saat produk disebut (label 720p lembut), `captionTopOnBroll: true` supaya caption tidak menutupi produk. Audio asli klip dipakai (`footageVolume: 1`), musik sangat pelan (`musicVolume` ±0,1).
- Gabungkan klip terpilih (urut shot) jadi satu file. Klip Flow punya codec yang sama, jadi bisa tanpa encode ulang:
  ```bash
  printf "file '%s'\n" S1.mp4 S2.mp4 S3.mp4 S4.mp4 S5.mp4 > list.txt
  ffmpeg -f concat -safe 0 -i list.txt -c copy public/flow.mp4
  ```
- Pakai komposisi `Footage` (bagian 4b): `file: 'flow.mp4'`, `cuts` untuk memangkas tiap shot sampai total 15 detik, `broll` untuk menempel packshot/end card asli, `words` boleh diisi teks layar bertimer.
- Klip Flow tanpa dialog berisi audio buatan AI: bisukan (`footageVolume: 0` di `src/audioConfig.ts`) lalu isi musik/VO dari ElevenLabs (`references/elevenlabs-audio.md`), atau video tanpa suara (`--no-audio-ok`). Klip talking head: pakai audio aslinya.
- Teks layar, logo, klaim (whitelist), dan end card dibuat di Remotion, bukan di Flow.
- QC akhir tetap dengan `video_gate.py`.

## 9. Laporan ke user

```
Flow: <Nama> · draft 360p · batas <N> credit
| Shot | Durasi | Versi | Status | Catatan |
|---|---|---|---|---|
| S1 Busa | 3 s | 2 | v1 oke | - |
| S2 Pump | 4 s | 2 | v1 oke | tangan aman |
Credit terpakai: 38 / 300
Langkah berikutnya: pilih versi per shot, lalu upscale 720p (perlu izin download)
```

## Larangan

- Jangan generate 720p sebelum user memilih versi 360p.
- Jangan melewati batas credit. Jangan klik **Extend** atau edit klip lewat prompt tanpa izin (keduanya memakai credit).
- Jangan download atau ekspor tanpa izin user.
- Jangan minta Flow menulis teks, logo, atau klaim.
- Jangan memakai packshot iklan jadi sebagai start frame.
- Mode **Ingredients** belum diuji. **Characters**: membuat karakter sudah dicoba (+ → Create character → Add from project, isi nama + Character info, voice kustom, potret bersih; tidak ada biaya credit yang tampil), tetapi memakai karakter di Video → Ingredients belum diuji. Kalau prompt menolak dengan "The selected model does not support the added ingredients", hapus ingredient yang terpasang otomatis di kotak prompt. Kalau mau dicoba, bilang ke user dan pakai 360p.
