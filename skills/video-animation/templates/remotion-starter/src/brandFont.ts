import {continueRender, delayRender, staticFile} from 'remotion';
import {BRAND} from './shots';

// Font brand dimuat sekali dan dipakai kedua komposisi (Main dan Footage).
if (BRAND.fontFile) {
  const handle = delayRender('Memuat font brand');
  const face = new FontFace('BrandFont', `url(${staticFile(BRAND.fontFile)})`);
  face
    .load()
    .then((loaded) => {
      document.fonts.add(loaded);
      continueRender(handle);
    })
    .catch((err) => {
      console.error('Font brand gagal dimuat', err);
      continueRender(handle);
    });
}

export const FONT = BRAND.fontFile ? `BrandFont, ${BRAND.fontFamily}` : BRAND.fontFamily;
