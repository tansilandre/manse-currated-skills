import React from 'react';
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {BRAND} from './shots';
import {FOOTAGE, Word, footageSeconds} from './footageConfig';
import {Soundtrack} from './Soundtrack';
import {AUDIO} from './audioConfig';
import {FONT} from './brandFont';

// Safe zone 1080x1920 untuk teks: x 120–950, y 246–1620.
const SAFE = {top: 246, right: 130, bottom: 300, left: 120};

type Placed = Word & {outStart: number; outEnd: number; cut: number};

// Petakan waktu kata dari file sumber ke waktu video hasil (setelah dipotong).
const placeWords = (): Placed[] => {
  const out: Placed[] = [];
  let offset = 0;
  FOOTAGE.cuts.forEach((cut, ci) => {
    for (const w of FOOTAGE.words) {
      if (w.start >= cut.from && w.end <= cut.to) {
        out.push({...w, outStart: offset + (w.start - cut.from), outEnd: offset + (w.end - cut.from), cut: ci});
      }
    }
    offset += cut.to - cut.from;
  });
  return out;
};

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const words = placeWords();
  const activeIndex = words.findIndex((w) => t >= w.outStart && t < w.outEnd + 0.25);
  if (activeIndex < 0) return null;
  // Kelompok kata tidak melewati batas potongan.
  const n = FOOTAGE.captionWords;
  const cutStart = words.findIndex((w) => w.cut === words[activeIndex].cut);
  const groupStart = cutStart + Math.floor((activeIndex - cutStart) / n) * n;
  const group = words.slice(groupStart, groupStart + n).filter((w) => w.cut === words[activeIndex].cut);
  // Saat B-roll tampil, caption pindah ke atas supaya tidak menutupi produk.
  const onBroll = FOOTAGE.broll.some((b) => t >= b.at && t < b.at + b.duration);
  const top = onBroll && FOOTAGE.captionTopOnBroll;
  return (
    <AbsoluteFill
      style={{
        justifyContent: top ? 'flex-start' : 'flex-end',
        alignItems: 'center',
        padding: top ? `${SAFE.top}px ${SAFE.right}px 0 ${SAFE.left}px` : `0 ${SAFE.right}px ${SAFE.bottom}px ${SAFE.left}px`,
      }}
    >
      <div
        style={{
          fontFamily: FONT,
          fontSize: 74,
          fontWeight: 800,
          textAlign: 'center',
          lineHeight: 1.15,
          color: '#FFFFFF',
          textShadow: '0 4px 24px rgba(0,0,0,0.65)',
        }}
      >
        {group.map((w, i) => {
          const active = groupStart + i === activeIndex;
          return (
            <span key={`${w.text}-${i}`} style={{marginRight: 18, color: active ? BRAND.accent : '#FFFFFF'}}>
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Broll: React.FC<{image: string; frames: number}> = ({image, frames}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 6, frames - 6, frames], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const scale = interpolate(frame, [0, frames], [1, 1.08]);
  return (
    <AbsoluteFill style={{opacity, overflow: 'hidden'}}>
      <Img src={staticFile(image)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`}} />
    </AbsoluteFill>
  );
};

export const Footage: React.FC = () => {
  const {fps} = useVideoConfig();
  let from = 0;
  return (
    <AbsoluteFill style={{backgroundColor: '#000000'}}>
      {FOOTAGE.cuts.map((cut, i) => {
        const start = from;
        const length = Math.round((cut.to - cut.from) * fps);
        from += length;
        return (
          <Sequence key={i} from={start} durationInFrames={length} name={`Cut ${i + 1}`}>
            <OffthreadVideo
              src={staticFile(FOOTAGE.file)}
              startFrom={Math.round(cut.from * fps)}
              volume={AUDIO.footageVolume}
              style={{width: '100%', height: '100%', objectFit: 'cover'}}
            />
          </Sequence>
        );
      })}
      {FOOTAGE.broll.map((b, i) => (
        <Sequence key={`b${i}`} from={Math.round(b.at * fps)} durationInFrames={Math.round(b.duration * fps)} name={`B-roll ${i + 1}`}>
          <Broll image={b.image} frames={Math.round(b.duration * fps)} />
        </Sequence>
      ))}
      <Captions />
      <Soundtrack totalFrames={Math.round(footageSeconds() * fps)} />
    </AbsoluteFill>
  );
};
