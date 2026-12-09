import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import {Footage} from './Footage';
import {FPS, HEIGHT, WIDTH, totalFrames} from './shots';
import {footageSeconds} from './footageConfig';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Animasi dari gambar (src/shots.ts) */}
      <Composition id="Main" component={Main} durationInFrames={totalFrames()} fps={FPS} width={WIDTH} height={HEIGHT} />
      {/* Edit footage asli: potong, caption per kata, B-roll (src/footageConfig.ts) */}
      <Composition
        id="Footage"
        component={Footage}
        durationInFrames={Math.round(footageSeconds() * FPS)}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
    </>
  );
};
