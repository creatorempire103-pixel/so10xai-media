import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, spring, interpolate} from 'remotion';
import {Fonts, F, sec} from './style';

// Side-by-side: small "before" card (raw), tall "after" card (edited), same audio.
// The edited render must exist at public/after.mp4 first (npm run render, then copy).
export const BeforeAfter: React.FC<{raw: string; after: string; start: number; accent: string; styleName: string}> = ({raw, after, start, accent, styleName}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = spring({frame, fps, config: {damping: 16, stiffness: 180}});
  const b = spring({frame: frame - 14, fps, config: {damping: 16, stiffness: 180}}); // after lands 470ms later
  const tag = (t: string, c: string) => (
    <div style={{fontFamily: F.hook, fontSize: 40, color: c, letterSpacing: 2, marginBottom: 14}}>{t}</div>
  );
  return (
    <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 100%, #1b1b28, #07070b)', alignItems: 'center'}}>
      <Fonts />
      <div style={{position: 'absolute', top: 70, fontFamily: F.ui, fontWeight: 800, fontSize: 54, color: '#fff', textAlign: 'center'}}>
        {styleName}
        <div style={{fontWeight: 500, fontSize: 30, color: '#9a9aae', marginTop: 6}}>raw clip → one template</div>
      </div>
      <div style={{position: 'absolute', top: 260, left: 40, width: 380, opacity: a, transform: `translateY(${(1 - a) * 40}px)`}}>
        {tag('BEFORE', '#8a8a99')}
        <div style={{width: 380, height: 676, borderRadius: 22, overflow: 'hidden', border: '2px solid #2c2c3a', filter: 'saturate(.85)'}}>
          <OffthreadVideo src={staticFile(raw)} muted startFrom={sec(start)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      </div>
      <div style={{position: 'absolute', top: 260, right: 40, width: 580, opacity: b, transform: `translateY(${(1 - b) * 40}px)`}}>
        {tag('AFTER', accent)}
        <div style={{width: 580, height: 1031, borderRadius: 26, overflow: 'hidden', border: `3px solid ${accent}`, boxShadow: `0 0 60px ${accent}55`}}>
          <OffthreadVideo src={staticFile(after)} startFrom={sec(start)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </div>
      </div>
      <div style={{position: 'absolute', bottom: 120, fontFamily: F.ui, fontWeight: 600, fontSize: 32, color: '#9a9aae', opacity: interpolate(frame, [20, 35], [0, 1], {extrapolateRight: 'clamp'})}}>
        captions · glass chips · cards · pacing
      </div>
    </AbsoluteFill>
  );
};
