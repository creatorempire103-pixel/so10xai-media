import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, random} from 'remotion';
import {Colors, Word} from '../types';
import {F, sec, wordProgress} from '../style';

// ---------- White question card: big grey "?", small black words, bold blue key phrase ----------
export const QuestionCard: React.FC<{small: Word[]; big: Word[]; colors: Colors}> = ({small, big, colors}) => {
  const frame = useCurrentFrame();
  // Active word = last big word that has started; it carries the blue glow.
  const active = big.reduce((a, w, i) => (frame >= sec(w.t) ? i : a), -1);
  return (
    <AbsoluteFill style={{background: '#FBFBFC', justifyContent: 'center', alignItems: 'center'}}>
      <div style={{position: 'absolute', fontFamily: F.hook, fontSize: 560, color: '#DADADF', lineHeight: 1}}>?</div>
      <div style={{position: 'relative', textAlign: 'center'}}>
        <div style={{fontFamily: F.end, fontWeight: 500, fontSize: 40, color: '#111', marginBottom: 6}}>
          {small.map((w, i) => {
            const p = wordProgress(frame, w.t);
            return (
              <span key={i} style={{margin: '0 0.16em', opacity: frame < sec(w.t) - 2 ? 0 : interpolate(p, [0, 1], [0.3, 1]), color: p < 1 ? '#888' : '#111'}}>
                {w.w}
              </span>
            );
          })}
        </div>
        <div style={{fontFamily: F.ui, fontWeight: 800, fontSize: 82, color: colors.ink, letterSpacing: -1}}>
          {big.map((w, i) => {
            const p = wordProgress(frame, w.t);
            if (frame < sec(w.t) - 2) return <span key={i} style={{margin: '0 0.14em', opacity: 0}}>{w.w}</span>;
            return (
              <span key={i} style={{position: 'relative', margin: '0 0.14em', display: 'inline-block', filter: `blur(${(1 - p) * 8}px)`}}>
                {i === active && (
                  <span style={{position: 'absolute', left: '50%', top: '50%', width: 520, height: 520, transform: 'translate(-50%,-50%)', borderRadius: '50%', background: `radial-gradient(closest-side, ${colors.ink}55, ${colors.ink}00)`, zIndex: -1}} />
                )}
                {w.w}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Blue card: pixel-dissolve entry, outlined text boxes ----------
const CELL = 60;
export const BlueCard: React.FC<{from: number; boxes: Word[]; colors: Colors}> = ({from, boxes, colors}) => {
  const frame = useCurrentFrame() - sec(from);
  const cols = Math.ceil(1080 / CELL);
  const rows = Math.ceil(1920 / CELL);
  const DUR = 14; // frames for the sweep
  const cells: React.ReactNode[] = [];
  let done = true;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const reveal = (c / cols) * DUR + random(`px-${r}-${c}`) * 6;
      if (frame < reveal + 3) done = false;
      if (frame >= reveal + 3) continue; // will be covered by the solid background below
      const state = frame < reveal ? 'hidden' : 'white';
      if (state === 'hidden') continue;
      cells.push(<div key={`${r}-${c}`} style={{position: 'absolute', left: c * CELL, top: r * CELL, width: CELL, height: CELL, background: '#fff'}} />);
    }
  }
  // Solid blue grows in behind the white edge, cell by cell.
  const mask: React.ReactNode[] = [];
  if (!done) {
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const reveal = (c / cols) * DUR + random(`px-${r}-${c}`) * 6;
      if (frame >= reveal + 3) mask.push(<div key={`m${r}-${c}`} style={{position: 'absolute', left: c * CELL, top: r * CELL, width: CELL + 1, height: CELL + 1, background: colors.card}} />);
    }
  }
  return (
    <AbsoluteFill>
      {done ? <AbsoluteFill style={{background: colors.card}} /> : mask}
      {cells}
      <AbsoluteFill style={{background: 'radial-gradient(60% 40% at 50% 45%, rgba(255,255,255,.18), rgba(255,255,255,0))', opacity: done ? 1 : 0}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', gap: 34, flexDirection: 'column'}}>
        {boxes.map((b, i) => {
          const f = frame + sec(from);
          const boxIn = interpolate(f, [sec(b.t) - 4, sec(b.t) + 4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          const txt = wordProgress(f, b.t + 0.1);
          if (f < sec(b.t) - 4) return <div key={i} style={{height: 96}} />;
          return (
            <div key={i} style={{
              border: '4px solid #fff', borderRadius: 18, padding: '12px 40px', minWidth: 420, textAlign: 'center',
              opacity: boxIn, transform: `translateX(${i % 2 ? -30 : 30}px) scaleX(${0.9 + 0.1 * boxIn})`,
              fontFamily: F.ui, fontWeight: 700, fontSize: 60, color: '#fff',
              textShadow: `0 0 ${18 * (1.4 - txt)}px rgba(255,255,255,.9)`, boxShadow: '0 0 24px rgba(255,255,255,.25)',
            }}>
              <span style={{opacity: txt, filter: `blur(${(1 - txt) * 6}px)`}}>{b.w}</span>
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- End card: typed title, URL fades grey -> black ----------
export const EndCard: React.FC<{from: number; title: string; url: string}> = ({from, title, url}) => {
  const frame = useCurrentFrame() - sec(from);
  const chars = Math.floor(interpolate(frame, [4, 4 + title.length * 1.2], [0, title.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  const urlP = interpolate(frame, [title.length * 1.2, title.length * 1.2 + 15], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const g = Math.round(interpolate(urlP, [0, 1], [160, 17]));
  return (
    <AbsoluteFill style={{background: '#fff'}}>
      <div style={{position: 'absolute', top: 640, width: '100%', textAlign: 'center', fontFamily: F.end, fontWeight: 600, fontSize: 58, color: '#111', letterSpacing: -0.5}}>
        {title.slice(0, chars)}
      </div>
      <div style={{position: 'absolute', top: 1180, width: '100%', textAlign: 'center', fontFamily: F.end, fontWeight: 600, fontSize: 34, color: `rgb(${g},${g},${g})`, opacity: urlP}}>
        {url}
      </div>
    </AbsoluteFill>
  );
};
