// Edit file ini per video. Semua gambar ditaruh di folder public/ project ini.
// Isi BRAND dari Brand Profile (1_Brand/Brand_Profile_vX.Y.md).

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;
export const CROSSFADE = 8; // frame tumpang-tindih antar shot

export const BRAND = {
  background: '#FFEBD2',
  text: '#1F2A33',
  accent: '#B34E33',
  // fontFile: file font di public/ (mis. 'brand-font.woff2'). Kosongkan untuk font sistem.
  fontFile: '',
  fontFamily: 'Georgia, serif',
};

export type Shot = {
  image: string; // scene bersih (tanpa teks), mis. 'hero.png'
  durationInFrames: number;
  plate?: string; // opsional: latar tanpa produk, untuk parallax
  cutout?: string; // opsional: PNG produk transparan
  text?: string; // teks layar (kinetic, per kata)
  textPosition?: 'top' | 'bottom';
  zoomTo?: number; // 1.06–1.15 (default 1.10); lebih kecil = lebih tenang, tapi cek gate "bagian diam"
  panX?: number; // geser horizontal dalam px selama shot (mis. -40)
};

export const SHOTS: Shot[] = [
  {image: 'scene-1.png', text: 'Hook di 1,5 detik pertama', textPosition: 'top', durationInFrames: 45},
  {image: 'scene-2.png', cutout: 'product-cutout.png', text: 'Satu benefit utama', textPosition: 'top', durationInFrames: 150},
  {image: 'scene-3.png', text: 'Bukti atau suasana', textPosition: 'bottom', durationInFrames: 135, panX: -40},
  {image: 'scene-1.png', cutout: 'product-cutout.png', text: 'CTA singkat', textPosition: 'top', durationInFrames: 120},
];

export const totalFrames = () =>
  SHOTS.reduce((sum, s) => sum + s.durationInFrames, 0);
