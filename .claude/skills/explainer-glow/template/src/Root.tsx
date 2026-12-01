import React from 'react';
import {Composition} from 'remotion';
import {Explainer} from './Explainer';
import {BeforeAfter} from './BeforeAfter';
import {Edit} from './types';
import {FPS, W, H, sec} from './style';
import editJson from './edit.json';

const edit = editJson as unknown as Edit;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ExplainerGlow" component={Explainer} durationInFrames={sec(edit.duration)} fps={FPS} width={W} height={H} defaultProps={{edit}} />
    <Composition
      id="BeforeAfter"
      component={BeforeAfter}
      durationInFrames={sec(Math.min(22, edit.duration))}
      fps={FPS}
      width={W}
      height={H}
      defaultProps={{raw: edit.video, after: 'after.mp4', start: 0, accent: '#F5C832', styleName: 'Explainer Glow'}}
    />
  </>
);
