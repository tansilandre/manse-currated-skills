# Remotion starter (Content Studio)

Starter siap pakai ada di folder skill ini: `templates/remotion-starter/`. Sudah diuji (Remotion 4.0.549, TypeScript 7, 2026-12-09): komposisi `Main` 15 detik dari gambar dan `Footage` 8 detik dari klip 16:9, keduanya 1080×1920 30 fps dan lolos `video_gate.py`. Audio (voice-over, musik dengan ducking, SFX) diuji di demo Product Reveal: −18,0 LUFS setelah `master_audio.py`.

## Isi starter

| File | Fungsi |
|---|---|
| `src/shots.ts` | Komposisi `Main` (animasi dari gambar): warna brand, font, daftar shot (gambar, cutout, teks, durasi, zoom) |
| `src/Main.tsx` | Komponen gerak: KenBurns (zoom + drift), Cutout (spring masuk + melayang + bayangan), Caption (per kata, di safe zone), crossfade 8 frame |
| `src/footageConfig.ts` | Komposisi `Footage` (edit footage asli): file, bagian yang dipakai (`cuts`), transkrip per kata, B-roll |
| `src/Footage.tsx` | Potongan footage di-crop 9:16, caption per kata dengan kata aktif berwarna aksen, B-roll fade in/out |
| `src/audioConfig.ts` | Musik (volume, ducking, fade), cue voice-over dan SFX, volume audio asli footage |
| `src/Soundtrack.tsx` | Memutar musik + VO + SFX di kedua komposisi; musik turun otomatis saat VO bicara |
| `src/Root.tsx` | Dua komposisi, `Main` dan `Footage`; durasi dihitung otomatis |
| `remotion.config.ts` | Render tidak pernah menimpa file yang sudah ada |
| `public/` | Taruh salinan gambar, cutout, font, dan audio di sini |

## Mulai video baru

macOS / Linux (dari folder `3_Video_Animation/`):
```bash
cp -R "${CODEX_HOME:-$HOME/.codex}/skills/video-animation/templates/remotion-starter" 4_Edit/<Nama_Video>
cd 4_Edit/<Nama_Video>
rm -f public/.gitkeep
npm install remotion @remotion/cli react react-dom
npm install -D typescript @types/react
npx remotion versions > VERSIONS.md
```
Windows PowerShell:
```powershell
Copy-Item -Recurse "$env:USERPROFILE\.codex\skills\video-animation\templates\remotion-starter" "4_Edit\<Nama_Video>"
cd "4_Edit\<Nama_Video>"
Remove-Item public\.gitkeep -ErrorAction SilentlyContinue
npm install remotion @remotion/cli react react-dom
npm install -D typescript @types/react
npx remotion versions > VERSIONS.md
```
Render pertama kali mengunduh Chrome Headless Shell (sekali saja, butuh internet).

## Isi shot

1. Salin gambar dari `3_Assets/1_From_Image/` ke `public/` (nama pendek tanpa spasi, mis. `hero.png`).
2. Edit `src/shots.ts`:
   ```ts
   export const SHOTS: Shot[] = [
     {image: 'hero.png', text: 'Kulit bayi sensitif?', textPosition: 'top', durationInFrames: 45},
     {image: 'bathroom.png', plate: 'bathroom-plate.png', cutout: 'bottle.png', text: 'Lembut sejak pemakaian pertama', durationInFrames: 150},
     {image: 'texture.png', text: 'Busa halus, bilas bersih', textPosition: 'bottom', durationInFrames: 135, panX: -40},
     {image: 'hero.png', cutout: 'bottle.png', text: 'Cek di link bio', durationInFrames: 120},
   ];
   ```
   30 frame = 1 detik. Total di atas = 450 frame = 15 detik.
3. Warna & font dari Brand Profile ke `BRAND` (font: taruh file `.woff2`/`.ttf` di `public/`, isi `fontFile`).

## Perintah

```bash
npx tsc --noEmit                                                     # typecheck
npx remotion studio src/index.ts                                     # preview di browser (opsional)
npx remotion still src/index.ts Main ../../5_Review/stills/<Nama>_v1.0_f045.png --frame=45
npx remotion render src/index.ts Main ../../5_Review/renders/<Nama>_v1.0.mp4 --codec=h264
```

Frame untuk stills: awal, tengah, akhir tiap shot. Contoh untuk shot di atas: 10, 40, 60, 120, 190, 200, 260, 330, 340, 400, 449.

## Audio

Bikin voice-over, musik, dan SFX dengan ElevenLabs (`references/elevenlabs-audio.md`), salin ke `public/`, lalu isi `src/audioConfig.ts`:
```ts
export const AUDIO = {
  music: 'music.mp3', musicVolume: 0.3, duckTo: 0.35, fadeInSeconds: 0.4, fadeOutSeconds: 1.0,
  vo: [{file: 'vo1.mp3', at: 0.1, seconds: 1.35}] as Cue[],
  sfx: [{file: 'whoosh.mp3', at: 1.3, seconds: 1, volume: 0.45}] as Cue[],
  footageVolume: 1,
};
```
Hanya audio berlisensi jelas. Setelah render, cek dengan `video_gate.py` (sekitar −18 LUFS, true peak ≤ −1 dBTP). Loudness FAIL: `master_audio.py` ke file versi baru, jangan tebak-tebak volume.

## Masalah umum

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| `File ... already exists` | Proteksi tidak menimpa | Render ke nama versi baru (`_v1.1.mp4`) |
| Gambar tidak muncul / 404 | File tidak di `public/` atau nama beda | Cek nama di `shots.ts` sama persis dengan file di `public/` |
| Gate: Loudness FAIL | Level mix meleset | `python3 scripts/master_audio.py in_v1.2.mp4 out_v1.3.mp4 --lufs -18`, lalu gate lagi |
| Musik senyap sebelum video selesai | Musik generate punya ending sendiri | Generate lebih panjang dengan "no fade-out, no ending" |
| Gate: "gerak sangat halus" | Zoom pelan di gambar yang halus | Naikkan `zoomTo` (1.12–1.15), tambah `panX`, atau pakai cutout + plate |
| Gate: "bagian beku" / "ekor beku" | Shot benar-benar diam | Pastikan tiap shot punya gerak sampai frame terakhir |
| Teks terpotong | Kalimat terlalu panjang | Maksimal ±6 kata per teks layar, pecah jadi dua shot |
| Gambar pecah saat zoom | Gambar 1024 px di-zoom terlalu besar | `zoomTo` ≤ 1.15, atau minta gambar lebih besar ke sesi gambar |
| TypeScript error `moduleResolution` | Versi TypeScript lama/baru beda | Pakai `tsconfig.json` dari starter (`"moduleResolution": "bundler"`) |
