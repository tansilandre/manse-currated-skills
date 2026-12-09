# Audio dengan ElevenLabs: voice-over, musik, SFX, transkrip

Diuji 2026-12-09 (paket Creator) di demo Dermally Product Reveal 15 detik: 4 baris voice-over, 1 musik latar, 2 SFX, mastering, lolos `video_gate.py` di −18,0 LUFS / −1,4 dBTP. Video edit tanpa audio terasa belum jadi. Bagian ini menutup celah itu.

## 0. Akses (pilih satu)

| Cara | Untuk | Setup |
|---|---|---|
| **API key + script** (utama, sudah diuji) | Codex dan Claude Code | Simpan key di `.env` folder studio sebagai `ELEVENLABS_API_KEY=...` (nama lama `ELEVENLABS_APIKEY` juga terbaca). Script `scripts/elevenlabs_audio.py` membacanya sendiri dan tidak pernah mencetak key. |
| MCP ElevenLabs (opsional, belum diuji) | Claude | Customize → Connectors → Add custom connector → URL `https://api.elevenlabs.io/v1/mcp`, lalu login. |
| MCP ElevenLabs (opsional, belum diuji) | Codex | `codex mcp add elevenlabs --url https://api.elevenlabs.io/v1/mcp` lalu `codex mcp login elevenlabs`. |

Aturan key: jangan minta user menempel API key di chat, jangan tulis key ke file selain `.env`, jangan commit `.env`. Kalau key tidak ada, bilang ke user di mana menaruhnya.

**Credit:** setiap generate memakai credit ElevenLabs user. Cek sisa dulu, generate hanya yang diminta, laporkan pemakaian.
```bash
python3 "$SKILL/scripts/elevenlabs_audio.py" quota
```
(`$SKILL` = folder skill ini, mis. `~/.codex/skills/video-animation` atau `~/.claude/skills/video-animation`. Windows: `py` dan `$env:USERPROFILE\...`.)

## 1. Voice-over (TTS) dengan timing per kata

1. Cari voice: Brand Profile biasanya menyebut voice (nama + id). Kalau belum ada, cari: `elevenlabs_audio.py voices --search indonesian` dan tawarkan 2–3 pilihan ke user.
2. Tulis script VO per shot (bukan satu blok panjang), supaya tiap baris bisa ditaruh tepat di awal shot-nya.
3. Tulis angka dan singkatan seperti diucapkan: `pH 5,5` → "pH lima koma lima".
4. Generate per baris:
   ```bash
   python3 "$SKILL/scripts/elevenlabs_audio.py" tts --voice <VOICE_ID> \
     --text "Lembut sejak mandi pertama." \
     --out 3_Assets/2_Audio/VO_S2_v1.0.mp3 --words 3_Assets/2_Audio/VO_S2_words_v1.0.json
   ```
   `--words` menyimpan timing tiap kata (detik). Pakai untuk caption per kata yang sinkron dengan suara.
5. Dengarkan atau minta user mendengarkan. Salah ucap/nada: ubah teks (tanda baca, ejaan fonetik), generate versi baru.

Model default `eleven_multilingual_v2` (bagus untuk bahasa Indonesia).

## 2. Musik latar

```bash
python3 "$SKILL/scripts/elevenlabs_audio.py" music --seconds 20 --out 3_Assets/2_Audio/Music_Bed_v1.0.mp3 \
  --prompt "Gentle warm instrumental bed for <brand/topik>: <instrumen>, <mood>, around 85 bpm, no vocals, steady full arrangement from start to finish, no intro build-up, no fade-out, no ending, loopable"
```
- Minta **lebih panjang** dari video (20 detik untuk video 15 detik) dan tulis "no fade-out, no ending". Musik yang dibuat dengan ending sendiri bisa senyap sebelum CTA (kejadian di uji coba: musik 16 detik sudah fade dari detik 10).
- Cek profil loudness musik sebelum dipakai; kalau ada bagian senyap di tengah/akhir, generate ulang.
- Musik ElevenLabs dipakai sesuai lisensi paket user. Catat di `3_Assets/Assets_Log.md`: sumber, prompt, tanggal.

## 3. Sound effect

```bash
python3 "$SKILL/scripts/elevenlabs_audio.py" sfx --text "very soft airy whoosh transition, gentle, short" --seconds 1 \
  --out 3_Assets/2_Audio/SFX_Whoosh_v1.0.mp3
```
Satu set kecil per video (whoosh untuk transisi, pop/tick untuk produk masuk atau angka). Jangan putar SFX yang sama dua kali berturut-turut (lihat `remotion-video-build`, "sound by event").

## 4. Transkrip footage (speech-to-text)

Untuk talking head / review produk (bagian 4b), ganti langkah whisper dengan:
```bash
python3 "$SKILL/scripts/elevenlabs_audio.py" stt --file ../0_Source/rekaman.mp4 --out 2_Script/Words_<Nama>_v1.0.json --language ind
```
Hasilnya daftar `{text, start, end}` (detik di file sumber), siap disalin ke `words` di `src/footageConfig.ts`. Koreksi nama brand/produk sesuai Brand Profile sebelum dipakai sebagai caption.

## 5. Mix di Remotion

Isi `src/audioConfig.ts` (starter sudah punya `Soundtrack`, dipakai di komposisi `Main` dan `Footage`):
```ts
export const AUDIO = {
  music: 'music.mp3', musicVolume: 0.3, duckTo: 0.35, fadeInSeconds: 0.4, fadeOutSeconds: 1.0,
  vo: [{file: 'vo1.mp3', at: 0.1, seconds: 1.35}, {file: 'vo2.mp3', at: 1.75, seconds: 1.58}] as Cue[],
  sfx: [{file: 'whoosh.mp3', at: 1.3, seconds: 1, volume: 0.45}] as Cue[],
  footageVolume: 1, // 0 untuk membisukan audio asli footage (mis. audio AI dari Google Flow)
};
```
- `seconds` = durasi file (`ffprobe -v error -show_entries format=duration -of csv=p=0 vo1.mp3`).
- Musik otomatis turun ke `duckTo` saat VO bicara, fade in di awal dan fade out di akhir.
- Taruh VO sedikit setelah awal shot (0,1–0,3 s) dan SFX transisi sedikit sebelum cut.
- Salin semua file audio ke `public/` project Remotion.

## 6. Ukur dan master

1. Render, lalu `video_gate.py` (target default −18 ± 2 LUFS, true peak ≤ −1 dBTP).
2. Loudness FAIL? Jangan ubah-ubah volume tebak-tebakan. Master audionya (video disalin apa adanya, dua pass loudnorm):
   ```bash
   python3 "$SKILL/scripts/master_audio.py" 5_Review/renders/<Nama>_v1.2.mp4 5_Review/renders/<Nama>_v1.3.mp4 --lufs -18
   ```
   Lalu `video_gate.py` lagi pada file baru.
3. Cek keseimbangan suara: VO harus jelas di atas musik (di uji coba VO ±7–9 dB di atas musik). Cara cepat mengukur per detik:
   ```bash
   ffmpeg -i video.mp4 -map 0:a -af "ebur128=metadata=1,ametadata=print:key=lavfi.r128.M" -f null - 2>&1 | grep r128.M
   ```

## Larangan

- Jangan generate audio tanpa permintaan user atau melewati batas credit yang dia sebut.
- Jangan memakai voice clone suara orang lain tanpa izin orangnya.
- Jangan menimpa file audio atau render lama. Versi baru = file baru.
- Jangan mencetak, menyalin, atau meng-commit API key.
