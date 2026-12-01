// All times are in SECONDS on the raw video's timeline. Canvas is 1080x1920.

export type Word = {w: string; t: number};

export type Brand = {bold: string; regular: string; show: boolean};

export type Broll = {
  src: string; // file in public/
  from: number;
  to: number;
  srcStart?: number; // seconds into the b-roll file
  look?: 'clean' | 'screen'; // screen = desaturated + scanlines (screen-recording look)
  muted?: boolean;
};

export type Ev =
  | {type: 'hook'; from: number; to: number; lines: Word[][]; accentLine?: number; size?: number}
  | {type: 'subtitle'; from: number; to: number; words: Word[]; big?: string[]}
  | {type: 'glowWord'; from: number; to: number; words: Word[]}
  | {type: 'behindHead'; from: number; to: number; text: string; matte: string; y?: number}
  | {type: 'chips'; from: number; to: number; heading: string; items: Word[]}
  | {type: 'label'; from: number; to: number; text: string; x?: number; y?: number}
  | {type: 'lowerThird'; from: number; to: number; words: Word[]}
  | {type: 'questionCard'; from: number; to: number; small: Word[]; big: Word[]}
  | {type: 'blueCard'; from: number; to: number; boxes: Word[]}
  | {type: 'endCard'; from: number; to: number; title: string; url: string};

export type Edit = {
  video: string; // raw talking-head file in public/
  duration: number; // seconds to render
  brand: Brand;
  // Moves all A-roll overlays down (px) when the speaker's face sits low in frame.
  // Rule: overlays must stay below the chin. Reference framing = 0.
  yShift?: number;
  colors?: Partial<Colors>;
  broll: Broll[];
  events: Ev[];
};

export type Colors = {
  accent: string; // hook yellow
  label: string; // solid label chip
  card: string; // blue card background
  ink: string; // blue text on white
};

export const DEFAULT_COLORS: Colors = {
  accent: '#F5C832',
  label: '#1C1CF8',
  card: '#1E7BE6',
  ink: '#1F35E0',
};
