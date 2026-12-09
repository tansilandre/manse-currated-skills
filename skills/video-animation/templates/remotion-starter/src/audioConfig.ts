// Audio untuk kedua komposisi (Main dan Footage). Semua file audio ditaruh di folder public/.
// Bikin audionya dengan scripts/elevenlabs_audio.py (voice-over, musik, SFX) atau pakai file berlisensi.
// Waktu dalam detik di video hasil. `seconds` = durasi file (cek dengan ffprobe).

export type Cue = {file: string; at: number; seconds: number; volume?: number};

export const AUDIO = {
  music: '', // mis. 'music.mp3'. Kosong = tanpa musik.
  musicVolume: 0.22, // volume dasar musik (0–1)
  duckTo: 0.35, // musik turun ke 35% saat voice-over bicara
  fadeInSeconds: 0.4,
  fadeOutSeconds: 1.0,
  vo: [] as Cue[], // mis. [{file: 'vo1.mp3', at: 0.1, seconds: 1.35}]
  sfx: [] as Cue[], // mis. [{file: 'whoosh.mp3', at: 1.45, seconds: 1, volume: 0.5}]
  footageVolume: 1, // komposisi Footage: 0 = bisukan audio asli footage (mis. audio AI dari Google Flow)
};
