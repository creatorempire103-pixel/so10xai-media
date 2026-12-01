import React from 'react';
import {staticFile, interpolate, spring, Easing} from 'remotion';

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const sec = (s: number) => Math.round(s * FPS);

// Font stacks. All OFL, shipped in public/fonts.
export const F = {
  hook: "'RussoOne', sans-serif", // heavy wide caps
  tall: "'Anton', sans-serif", // condensed headline behind subject
  ui: "'Urbanist', sans-serif", // cards, subtitles, chips, lower third
  end: "'Inter', sans-serif", // end card
};

// Every composition must render this or text falls back to a serif.
export const Fonts: React.FC = () => {
  const face = (fam: string, file: string, weight = 400) =>
    `@font-face{font-family:'${fam}';src:url('${staticFile('fonts/' + file)}') format('woff2');font-weight:${weight};font-display:block;}`;
  const css = [
    face('RussoOne', 'RussoOne.woff2'),
    face('Anton', 'Anton.woff2'),
    ...[500, 600, 700, 800].map((w) => face('Urbanist', `Urbanist-${w}.woff2`, w)),
    ...[500, 600].map((w) => face('Inter', `Inter-${w}.woff2`, w)),
  ].join('\n');
  return <style>{css}</style>;
};

// ---- Measured motion values (from the reference, 29.97fps) ----
// Word reveal: dim/blurred -> solid in 6 frames.
export const WORD_IN = 6;
// Pop-in for chips/labels: spring, ~2-4% overshoot, settles ~10 frames.
export const pop = (frame: number, fps: number) =>
  spring({frame, fps, config: {damping: 14, stiffness: 220, mass: 0.6}});
// Exit for any overlay: 5 frames, no overshoot.
export const EXIT = 5;

export const wordProgress = (frame: number, at: number) =>
  interpolate(frame, [sec(at), sec(at) + WORD_IN], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

export const exitOpacity = (frame: number, to: number) =>
  interpolate(frame, [sec(to) - EXIT, sec(to)], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
