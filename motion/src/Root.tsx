import React from 'react';
import {Composition} from 'remotion';
import {Interview, TOTAL_FRAMES, FPS} from './Interview';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Interview"
    component={Interview}
    durationInFrames={TOTAL_FRAMES}
    fps={FPS}
    width={1920}
    height={1080}
  />
);
