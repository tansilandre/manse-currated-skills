import React from 'react';
import {Audio, Sequence, interpolate, staticFile, useVideoConfig} from 'remotion';
import {AUDIO, Cue} from './audioConfig';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Musik dengan fade in/out dan ducking otomatis di bawah voice-over, plus cue VO dan SFX.
export const Soundtrack: React.FC<{totalFrames: number}> = ({totalFrames}) => {
  const {fps} = useVideoConfig();
  const ramp = 6; // frame transisi ducking
  const voRanges = AUDIO.vo.map((v) => [v.at * fps, (v.at + v.seconds) * fps]);

  const musicVolume = (f: number) => {
    let duck = 1;
    for (const [s, e] of voRanges) {
      const inside = interpolate(f, [s - ramp, s, e, e + ramp], [0, 1, 1, 0], clamp);
      duck = Math.min(duck, 1 - inside * (1 - AUDIO.duckTo));
    }
    const fadeIn = interpolate(f, [0, AUDIO.fadeInSeconds * fps], [0, 1], clamp);
    const fadeOut = interpolate(f, [totalFrames - AUDIO.fadeOutSeconds * fps, totalFrames], [1, 0], clamp);
    return AUDIO.musicVolume * duck * fadeIn * fadeOut;
  };

  const cue = (c: Cue, key: string) => (
    <Sequence key={key} from={Math.round(c.at * fps)} durationInFrames={Math.ceil(c.seconds * fps) + 2} name={key}>
      <Audio src={staticFile(c.file)} volume={c.volume ?? 1} />
    </Sequence>
  );

  return (
    <>
      {AUDIO.music ? <Audio src={staticFile(AUDIO.music)} volume={musicVolume} /> : null}
      {AUDIO.vo.map((c, i) => cue(c, `VO ${i + 1}`))}
      {AUDIO.sfx.map((c, i) => cue(c, `SFX ${i + 1}`))}
    </>
  );
};
