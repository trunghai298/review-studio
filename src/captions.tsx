import React from 'react';
import { loadFont } from '@remotion/google-fonts/BeVietnamPro';

// Word-timed captions (from the narrated story-channel kit): phrases split at punctuation, at most 5 words / 24
// characters per caption, never splitting a two-syllable word listed in `keep`; a word lights up as it is spoken.

loadFont('normal', { weights: ['600', '700', '800'], subsets: ['latin', 'latin-ext', 'vietnamese'] });
export const SANS = 'Be Vietnam Pro';
export const INK = '#07080A';
export const TEXT = '#F6F2EA';

export type Word = { w: string; s: number; e: number; p: string }; // seconds in the clip, p = punctuation after
type TimedWord = { w: string; p: string; a: number; b: number }; // frames
type Chunk = { words: TimedWord[]; a: number };

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);
export const norm = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');

export const wordsBetween = (words: Word[], fromSec: number, toSec: number, fps = 30): TimedWord[] =>
  words.filter((x) => x.s >= fromSec && x.e <= toSec).map((x) => ({ w: x.w, p: x.p, a: (x.s - fromSec) * fps, b: (x.e - fromSec) * fps }));

export const chunkPhrases = (words: TimedWord[], maxWords = 5, maxChars = 24, keep: string[] = []): Chunk[] => {
  const pairs = new Set(keep.map((k) => k.split(' ').map(norm).join(' ')));
  const text = (ws: TimedWord[]) => ws.map((x) => x.w).join(' ');
  const out: Chunk[] = [];
  let phrase: TimedWord[] = [];
  const flush = () => {
    if (!phrase.length) return;
    const units: TimedWord[][] = [];
    for (const w of phrase) {
      const last = units[units.length - 1];
      if (last && pairs.has(`${norm(last[last.length - 1].w)} ${norm(w.w)}`)) last.push(w);
      else units.push([w]);
    }
    const total = text(phrase).length;
    const k = Math.min(units.length, Math.max(1, Math.ceil(phrase.length / maxWords), Math.ceil(total / maxChars)));
    const target = total / k;
    const groups: TimedWord[][] = [];
    let cur: TimedWord[] = [];
    units.forEach((u, i) => {
      const need = k - groups.length - 1;
      const tooLong = cur.length >= 2 && text([...cur, ...u]).length > target * 1.15;
      if (cur.length && groups.length < k - 1 && (tooLong || units.length - i <= need)) {
        groups.push(cur);
        cur = [];
      }
      cur = [...cur, ...u];
    });
    groups.push(cur);
    for (const g of groups) out.push({ words: g, a: g[0].a });
    phrase = [];
  };
  for (const x of words) {
    phrase.push(x);
    if (/[.,?!:;…”"»)]/.test(x.p)) flush();
  }
  flush();
  return out;
};

const OUTLINE: React.CSSProperties = { WebkitTextStroke: '9px rgba(6,7,9,0.92)', paintOrder: 'stroke fill' };

export const Captions: React.FC<{ f: number; chunks: Chunk[]; y?: number; size?: number }> = ({ f, chunks, y = 1180, size = 72 }) => {
  let i = -1;
  for (let k = chunks.length - 1; k >= 0; k--) if (chunks[k].a - 2 <= f) { i = k; break; }
  if (i < 0) return null;
  const c = chunks[i];
  const last = c.words[c.words.length - 1];
  if (f > last.b + 45 && (i === chunks.length - 1 || chunks[i + 1].a - 2 > f)) return null;
  const k = easeOut(clamp((f - (c.a - 2)) / 4));
  const chars = c.words.map((x) => x.w).join(' ').length;
  const fs = Math.min(size, (1080 - 2 * 70) / (chars * 0.56));
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: fs, lineHeight: 1.25 }}>
      <div style={{ display: 'inline-block', transform: `translateY(${lerp(14, 0, k)}px)`, opacity: k, filter: 'drop-shadow(0 6px 16px rgba(0,0,0,0.55))' }}>
        {c.words.map((x, j) => (
          <span key={j} style={{ ...OUTLINE, color: f >= x.a - 1 ? TEXT : `${TEXT}73` }}>
            {x.w}
            {x.p === '?' || x.p === '!' ? x.p : ''}
            {j < c.words.length - 1 ? ' ' : ''}
          </span>
        ))}
      </div>
    </div>
  );
};
