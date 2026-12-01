import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {Edit, DEFAULT_COLORS, Ev} from './types';
import {Fonts, sec} from './style';
import {BrandChip, Vignette, Hook, Subtitle, GlowWord, BehindHead, Chips, Label, LowerThird, BrollClip} from './components/Overlays';
import {QuestionCard, BlueCard, EndCard} from './components/Cards';

const FULLSCREEN = new Set(['questionCard', 'blueCard', 'endCard']);

export const Explainer: React.FC<{edit: Edit}> = ({edit}) => {
  const frame = useCurrentFrame();
  const colors = {...DEFAULT_COLORS, ...edit.colors};
  const on = (from: number, to: number) => frame >= sec(from) && frame < sec(to);

  const activeBroll = edit.broll.find((b) => on(b.from, b.to));
  const activeEvents = edit.events.filter((e) => on(e.from, e.to));
  const fullscreen = activeEvents.find((e) => FULLSCREEN.has(e.type));

  const overlay = (e: Ev, i: number) => {
    switch (e.type) {
      case 'hook': return <Hook key={i} lines={e.lines} accentLine={e.accentLine} size={e.size} to={e.to} colors={colors} />;
      case 'subtitle': return <Subtitle key={i} words={e.words} big={e.big} to={e.to} />;
      case 'glowWord': return <GlowWord key={i} words={e.words} to={e.to} />;
      case 'behindHead': return <BehindHead key={i} text={e.text} matte={e.matte} from={e.from} to={e.to} y={e.y} colors={colors} />;
      case 'chips': return <Chips key={i} heading={e.heading} items={e.items} from={e.from} to={e.to} />;
      case 'label': return <Label key={i} text={e.text} x={e.x} y={e.y} from={e.from} to={e.to} colors={colors} />;
      case 'lowerThird': return <LowerThird key={i} words={e.words} from={e.from} to={e.to} colors={colors} />;
      default: return null;
    }
  };

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Fonts />
      {/* Raw A-roll always plays: it carries the voice under cards and b-roll */}
      <OffthreadVideo src={staticFile(edit.video)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      {!activeBroll && <Vignette />}
      {activeBroll && <BrollClip {...activeBroll} />}
      {activeEvents.filter((e) => e.type === 'behindHead').map(overlay)}
      <AbsoluteFill style={{transform: `translateY(${edit.yShift ?? 0}px)`}}>
        {activeEvents.filter((e) => !FULLSCREEN.has(e.type) && e.type !== 'behindHead').map(overlay)}
      </AbsoluteFill>
      {fullscreen?.type === 'questionCard' && <QuestionCard small={fullscreen.small} big={fullscreen.big} colors={colors} />}
      {fullscreen?.type === 'blueCard' && <BlueCard from={fullscreen.from} boxes={fullscreen.boxes} colors={colors} />}
      {fullscreen?.type === 'endCard' && <EndCard from={fullscreen.from} title={fullscreen.title} url={fullscreen.url} />}
      {edit.brand.show && fullscreen?.type !== 'endCard' && <BrandChip brand={edit.brand} />}
    </AbsoluteFill>
  );
};
