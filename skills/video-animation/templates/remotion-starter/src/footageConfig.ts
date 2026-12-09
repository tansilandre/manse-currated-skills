// Edit file ini untuk video dari footage asli (talking head, review produk, vlog).
// Semua waktu dalam detik. Footage dan gambar B-roll ditaruh di folder public/.

export type Cut = {from: number; to: number}; // bagian footage yang DIPAKAI (waktu di file sumber)
export type Word = {text: string; start: number; end: number}; // transkrip per kata (waktu di file sumber)
export type Broll = {at: number; duration: number; image: string}; // waktu di video hasil

export const FOOTAGE = {
  file: 'talk.mp4',
  // Buang jeda, "eee", dan take yang salah dengan memilih bagian yang dipakai saja.
  cuts: [
    {from: 0.0, to: 4.0},
    {from: 5.0, to: 9.0},
  ] as Cut[],
  // Dari skill video-word-timings (whisper) atau transkrip lain. Kosongkan kalau tanpa caption.
  words: [
    {text: 'Kulit', start: 0.3, end: 0.7},
    {text: 'bayi', start: 0.7, end: 1.1},
    {text: 'itu', start: 1.1, end: 1.3},
    {text: 'sensitif', start: 1.3, end: 2.0},
    {text: 'Pilih', start: 5.2, end: 5.6},
    {text: 'yang', start: 5.6, end: 5.8},
    {text: 'lembut', start: 5.8, end: 6.4},
    {text: 'setiap', start: 6.5, end: 6.9},
    {text: 'hari', start: 6.9, end: 7.4},
  ] as Word[],
  // Sisipan gambar dari sesi Image Generation, menutupi footage sebentar.
  broll: [{at: 5.0, duration: 1.6, image: 'scene-2.png'}] as Broll[],
  captionWords: 3, // jumlah kata yang tampil bersamaan
  captionTopOnBroll: true, // caption pindah ke atas saat B-roll tampil (produk biasanya di bawah)
};

export const footageSeconds = () => FOOTAGE.cuts.reduce((sum, c) => sum + (c.to - c.from), 0);
