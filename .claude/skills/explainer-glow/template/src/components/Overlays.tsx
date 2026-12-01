import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, OffthreadVideo, staticFile, Sequence} from 'remotion';
import {Brand, Colors, Word} from '../types';
import {F, sec, wordProgress, exitOpacity, pop} from '../style';

// ---------- Persistent brand chip (top-right) ----------
export const BrandChip: React.FC<{brand: Brand}> = ({brand}) => (
  <div
    style={{
      position: 'absolute', top: 54, right: 36, height: 68, padding: '0 20px',
      background: '#fff', borderRadius: 10, display: 'flex', alignItems: 'center', gap: 8,
      fontFamily: F.ui, fontSize: 33, color: '#222', boxShadow: '0 2px 10px rgba(0,0,0,.18)',
    }}
  >
    <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#222" strokeWidth="2">
      <rect x="3" y="5" width="18" height="15" rx="3" />
      <path d="M8 5V3M16 5V3M3 10h18" />
    </svg>
    <span style={{fontWeight: 800}}>{brand.bold}</span>
    <span style={{fontWeight: 500, marginLeft: -6}}>{brand.regular}</span>
  </div>
);

// ---------- Bottom vignette on A-roll ----------
export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{background: 'linear-gradient(to bottom, rgba(0,0,0,0) 62%, rgba(0,0,0,.55) 80%, rgba(0,0,0,.92) 100%)'}}
  />
);

// A word that arrives dim + blurred and resolves to solid.
const RevealWord: React.FC<{w: Word; color: string; dim?: string; style?: React.CSSProperties}> = ({w, color, dim = 'rgba(200,200,200,0.35)', style}) => {
  const frame = useCurrentFrame();
  const p = wordProgress(frame, w.t);
  const visible = frame >= sec(w.t) - 2;
  return (
    <span
      style={{
        display: 'inline-block', margin: '0 0.14em',
        color: p >= 1 ? color : dim,
        opacity: visible ? interpolate(p, [0, 1], [0.35, 1]) : 0,
        filter: `blur(${interpolate(p, [0, 1], [6, 0])}px)`,
        transform: `translateY(${interpolate(p, [0, 1], [8, 0])}px)`,
        ...style,
      }}
    >
      {w.w}
    </span>
  );
};

// ---------- 1. Hook caption: 2 lines, heavy wide caps, white / accent ----------
export const Hook: React.FC<{lines: Word[][]; accentLine?: number; size?: number; to: number; colors: Colors}> = ({lines, accentLine = 1, size = 92, to, colors}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: exitOpacity(frame, to)}}>
      <div style={{marginTop: 80, textAlign: 'center', fontFamily: F.hook, fontSize: size, lineHeight: 0.98, textShadow: '0 4px 18px rgba(0,0,0,.45)'}}>
        {lines.map((line, i) => (
          <div key={i}>
            {line.map((w, j) => (
              <RevealWord key={j} w={w} color={i === accentLine ? colors.accent : '#fff'} />
            ))}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 2. Small speech subtitle; words in `big` render as caps ----------
export const Subtitle: React.FC<{words: Word[]; big?: string[]; to: number}> = ({words, big = [], to}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: exitOpacity(frame, to)}}>
      <div style={{marginTop: 80, maxWidth: 860, textAlign: 'center', fontFamily: F.ui, fontWeight: 700, fontSize: 48, color: '#fff', textShadow: '0 2px 12px rgba(0,0,0,.55)', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'baseline'}}>
        {words.map((w, i) => {
          const isBig = big.includes(w.w);
          return (
            <RevealWord key={i} w={w} color="#fff" style={isBig ? {fontFamily: F.hook, fontWeight: 400, fontSize: 60, textTransform: 'uppercase'} : undefined} />
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 3. Glow-sweep: next word shows as a light blob before it lands ----------
export const GlowWord: React.FC<{words: Word[]; to: number}> = ({words, to}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: exitOpacity(frame, to)}}>
      <div style={{marginTop: 80, fontFamily: F.hook, fontSize: 64, color: '#fff', display: 'flex', gap: 26, textShadow: '0 2px 14px rgba(0,0,0,.5)'}}>
        {words.map((w, i) => {
          const start = sec(w.t);
          const blobStart = i === 0 ? start : sec(words[i - 1].t);
          if (frame < blobStart) return null;
          const p = interpolate(frame, [start - 2, start + 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <span key={i} style={{position: 'relative', display: 'inline-block'}}>
              <span style={{opacity: p, filter: `blur(${(1 - p) * 10}px)`}}>{w.w}</span>
              <span style={{position: 'absolute', inset: '-10px -16px', borderRadius: 40, background: 'radial-gradient(closest-side, rgba(255,255,255,.95), rgba(255,255,255,0))', opacity: 1 - p, filter: 'blur(6px)'}} />
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 4. Text behind subject + neon grid. Needs an alpha matte (scripts/matte.py) ----------
export const BehindHead: React.FC<{text: string; matte: string; from: number; to: number; y?: number; colors: Colors}> = ({text, matte, from, to, y = 40, colors}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame - sec(from), fps);
  const o = exitOpacity(frame, to);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <svg width={1080} height={700} style={{position: 'absolute', top: y - 40, opacity: p}}>
        <defs>
          <filter id="neon"><feGaussianBlur stdDeviation="5" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <g stroke="#fff" strokeWidth="3" fill="none" filter="url(#neon)" opacity=".85">
          <path d="M-40 120 Q540 30 1120 120" />
          <path d="M-40 330 Q540 250 1120 330" />
          <path d="M260 -20 Q200 330 120 700" />
          <path d="M820 -20 Q880 330 960 700" />
          <path d="M540 -20 L540 700" opacity=".5" />
        </g>
      </svg>
      <div
        style={{
          position: 'absolute', top: y, width: '100%', textAlign: 'center', fontFamily: F.tall,
          fontSize: 250, lineHeight: 1, color: colors.accent, letterSpacing: -2,
          textShadow: `0 10px 40px rgba(0,0,0,.6), 0 0 30px ${colors.accent}55`, transform: `scale(${0.9 + 0.1 * p})`, opacity: p,
        }}
      >
        {text}
      </div>
      {/* The person, cut out, drawn on top of the text */}
      <Sequence from={sec(from)} layout="none">
        <OffthreadVideo src={staticFile(matte)} transparent muted style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />
      </Sequence>
    </AbsoluteFill>
  );
};

// ---------- 5. Glass chips under a caps heading ----------
export const Chips: React.FC<{heading: string; items: Word[]; from: number; to: number}> = ({heading, items, from, to}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const hp = pop(frame - sec(from), fps);
  return (
    <AbsoluteFill style={{alignItems: 'center', opacity: exitOpacity(frame, to)}}>
      <div style={{position: 'absolute', top: 880, fontFamily: F.hook, fontSize: 66, color: '#fff', opacity: hp, transform: `scale(${0.85 + 0.15 * hp})`, textShadow: '0 3px 14px rgba(0,0,0,.45)'}}>
        {heading}
      </div>
      <div style={{position: 'absolute', top: 1000, display: 'flex', gap: 16, justifyContent: 'center'}}>
        {items.map((it, i) => {
          const p = pop(frame - sec(it.t), fps);
          if (frame < sec(it.t)) return null;
          return (
            <div key={i} style={{
              height: 176, minWidth: 176, padding: '0 26px', borderRadius: 24, display: 'flex', alignItems: 'center', justifyContent: 'center',
              background: 'linear-gradient(160deg, rgba(255,255,255,.22), rgba(255,255,255,.06))', backdropFilter: 'blur(16px)',
              border: '2px solid rgba(255,255,255,.38)', boxShadow: '0 10px 30px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.35)',
              fontFamily: F.ui, fontWeight: 700, fontSize: 44, color: '#fff', opacity: Math.min(1, p * 1.4), transform: `scale(${0.85 + 0.15 * p})`,
            }}>
              {it.w}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 6. Solid colour label chip ----------
export const Label: React.FC<{text: string; x?: number; y?: number; from: number; to: number; colors: Colors}> = ({text, x = 200, y = 1060, from, to, colors}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = pop(frame - sec(from), fps);
  return (
    <div style={{
      position: 'absolute', left: x, top: y, minWidth: 200, height: 196, padding: '0 22px', borderRadius: 22, background: colors.label,
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.ui, fontWeight: 700, fontSize: 40, color: '#fff',
      transform: `scale(${0.6 + 0.4 * p})`, opacity: Math.min(1, p * 1.5) * exitOpacity(frame, to), boxShadow: '0 12px 30px rgba(28,28,248,.35)',
    }}>
      {text}
    </div>
  );
};

// ---------- 7. Lower third: full-width white band, blue numbered tip ----------
export const LowerThird: React.FC<{words: Word[]; from: number; to: number; colors: Colors}> = ({words, from, to, colors}) => {
  const frame = useCurrentFrame();
  const wipe = interpolate(frame, [sec(from), sec(from) + 8], [0, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, top: 860, minHeight: 170, background: 'rgba(255,255,255,.97)', padding: '26px 60px',
      clipPath: `inset(0 ${100 - wipe}% -40px 0)`, boxShadow: '0 8px 28px rgba(0,0,0,.22)', opacity: exitOpacity(frame, to), display: 'flex', alignItems: 'center', justifyContent: 'center',
    }}>
      <div style={{fontFamily: F.ui, fontWeight: 700, fontSize: 46, lineHeight: 1.2, textAlign: 'center', display: 'flex', flexWrap: 'wrap', justifyContent: 'center'}}>
        {words.map((w, i) => (
          <RevealWord key={i} w={w} color={colors.ink} dim="rgba(120,140,255,.35)" style={{margin: '0 0.12em'}} />
        ))}
      </div>
    </div>
  );
};

// ---------- B-roll cutaway with slow push-in ----------
export const BrollClip: React.FC<{src: string; from: number; to: number; srcStart?: number; look?: 'clean' | 'screen'; muted?: boolean}> = ({src, from, to, srcStart = 0, look = 'clean', muted = true}) => {
  const frame = useCurrentFrame();
  const s = interpolate(frame, [sec(from), sec(to)], [1.0, 1.07], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence from={sec(from)} layout="none">
        <OffthreadVideo
          src={staticFile(src)}
          muted={muted}
          startFrom={sec(srcStart)}
          style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${s})`, filter: look === 'screen' ? 'saturate(.55) contrast(1.06) brightness(1.04)' : undefined}}
        />
      </Sequence>
      {look === 'screen' && (
        <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(255,255,255,.07) 0 2px, rgba(0,0,0,0) 2px 5px)'}} />
      )}
    </AbsoluteFill>
  );
};
