import React from 'react';
import {
  AbsoluteFill,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {BRAND, CROSSFADE, SHOTS, Shot} from './shots';

// Safe zone 1080x1920 untuk elemen diam: x 120–950, y 246–1620.
const SAFE = {top: 246, right: 130, bottom: 300, left: 120};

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
const FONT = BRAND.fontFile ? `BrandFont, ${BRAND.fontFamily}` : BRAND.fontFamily;

// Gambar diam yang tetap hidup: zoom pelan + geser sedikit, tidak pernah benar-benar diam.
const KenBurns: React.FC<{src: string; duration: number; zoomTo?: number; panX?: number; depth?: number}> = ({
  src,
  duration,
  zoomTo = 1.1,
  panX = 0,
  depth = 1,
}) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [0, duration], [0, 1], {extrapolateRight: 'clamp'});
  const scale = 1 + (zoomTo - 1) * t * depth;
  const driftY = -24 * t * depth; // naik pelan, supaya gambar halus pun tetap terasa bergerak
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `translate(${panX * t * depth}px, ${driftY}px) scale(${scale})`,
        }}
      />
    </AbsoluteFill>
  );
};

// Produk transparan masuk dengan spring, lalu melayang halus dan terus "creeping".
const Cutout: React.FC<{src: string; delay?: number}> = ({src, delay = 6}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame: frame - delay, fps, config: {damping: 14, stiffness: 110}});
  const float = Math.sin(frame / 14) * 8;
  const y = interpolate(enter, [0, 1], [140, 0]) + float;
  const creep = interpolate(frame, [0, 300], [1, 1.05]);
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: SAFE.bottom + 60}}>
      <Img
        src={staticFile(src)}
        style={{
          width: 600,
          opacity: enter,
          transform: `translateY(${y}px) scale(${creep})`,
          filter: 'drop-shadow(0 32px 40px rgba(0,0,0,0.22))',
        }}
      />
    </AbsoluteFill>
  );
};

// Teks masuk per kata, selalu di dalam safe zone.
const Caption: React.FC<{text: string; position: 'top' | 'bottom'}> = ({text, position}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = text.split(' ');
  return (
    <AbsoluteFill
      style={{
        padding: `${SAFE.top}px ${SAFE.right}px ${SAFE.bottom}px ${SAFE.left}px`,
        justifyContent: position === 'top' ? 'flex-start' : 'flex-end',
      }}
    >
      <div
        style={{
          fontFamily: FONT,
          fontSize: 78,
          fontWeight: 700,
          lineHeight: 1.12,
          color: BRAND.text,
          textShadow: '0 2px 18px rgba(255,255,255,0.55)',
        }}
      >
        {words.map((word, i) => {
          const p = spring({frame: frame - 4 - i * 3, fps, config: {damping: 200}});
          return (
            <span
              key={`${word}-${i}`}
              style={{
                display: 'inline-block',
                marginRight: 20,
                opacity: p,
                transform: `translateY(${(1 - p) * 22}px)`,
              }}
            >
              {word}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{shot: Shot; duration: number; fadeIn: boolean}> = ({shot, duration, fadeIn}) => {
  const frame = useCurrentFrame();
  const opacity = fadeIn ? interpolate(frame, [0, CROSSFADE], [0, 1], {extrapolateRight: 'clamp'}) : 1;
  return (
    <AbsoluteFill style={{opacity}}>
      {shot.plate ? (
        <KenBurns src={shot.plate} duration={duration} zoomTo={shot.zoomTo} panX={shot.panX} depth={0.4} />
      ) : (
        <KenBurns src={shot.image} duration={duration} zoomTo={shot.zoomTo} panX={shot.panX} />
      )}
      {shot.cutout ? <Cutout src={shot.cutout} /> : null}
      {shot.text ? <Caption text={shot.text} position={shot.textPosition ?? 'top'} /> : null}
    </AbsoluteFill>
  );
};

export const Main: React.FC = () => {
  let from = 0;
  return (
    <AbsoluteFill style={{backgroundColor: BRAND.background}}>
      {SHOTS.map((shot, i) => {
        const start = from;
        from += shot.durationInFrames;
        const isLast = i === SHOTS.length - 1;
        const length = shot.durationInFrames + (isLast ? 0 : CROSSFADE);
        return (
          <Sequence key={i} from={start} durationInFrames={length} name={`Shot ${i + 1}`}>
            <ShotView shot={shot} duration={length} fadeIn={i > 0} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
