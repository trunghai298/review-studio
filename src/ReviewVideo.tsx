import React from 'react';
import { AbsoluteFill, CalculateMetadataFunction, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { Captions, chunkPhrases, INK, SANS, Word, wordsBetween } from './captions';

// The reusable 9:16 product-review template (first used for JUSTDUN Z12, 2026-11-27). Everything that changes per
// product comes from the job's job.json (public/jobs/<slug>/job.json), passed as props:
//   npx remotion render src/index.ts ReviewVideo out/<slug>-raw.mp4 --props=public/jobs/<slug>/job.json
// then tools/master_review.py adds the music and brings it to -14 LUFS.
// On-screen AI-presenter and affiliate labels are off by default (`labels: true` in job.json shows them). Without them the
// disclosure comes from TikTok at posting: the "AI-generated content" label and the commercial content / Shop link
// disclosure must be switched on, and the caption keeps its AI + affiliate line.

export type ReviewClip = { file: string; line: string; from?: number; to: number; words: Word[] };
export type ReviewJob = {
  slug: string;
  product: { title: string; subtitle: string; accent?: string }; // the name card over the opening
  clips: ReviewClip[]; // presenter clips in order; from/to = the part used (s)
  swatches?: [string, string][]; // [hex, name] shown during the last clip; hex "" (e.g. sizes) = plain label
  card?: { from: number; to: number }; // when the product card shows (s, from the start)
  end: { title: string; line: string; seconds?: number }; // end card; "\n" in the title breaks the line
  keep?: string[]; // two-syllable words the captions must not split
  labels?: boolean; // show the on-screen AI + affiliate labels (default off)
};

const FPS = 30;
const LABEL_AI = 'Người dẫn do AI tạo';
const LABEL_AFFILIATE = 'Có liên kết tiếp thị (affiliate)';
const len = (c: ReviewClip) => Math.round((c.to - (c.from ?? 0)) * FPS);
const starts = (job: ReviewJob) => job.clips.reduce<number[]>((a, _c, i) => [...a, i ? a[i - 1] + len(job.clips[i - 1]) : 0], []);
const endAt = (job: ReviewJob) => { const s = starts(job); const n = job.clips.length - 1; return s[n] + len(job.clips[n]); };

export const reviewMetadata: CalculateMetadataFunction<ReviewJob> = ({ props }) => ({
  durationInFrames: endAt(props) + Math.round((props.end.seconds ?? 2.4) * FPS),
  props,
});

const pill: React.CSSProperties = {
  display: 'inline-flex', alignItems: 'center', gap: 12, padding: '12px 22px', borderRadius: 999, background: 'rgba(8,9,11,0.62)',
  color: '#F6F2EA', fontFamily: SANS, fontWeight: 700, fontSize: 30,
};

export const ReviewVideo: React.FC<ReviewJob> = (job) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const S = starts(job);
  const END = endAt(job);
  const i = Math.max(0, S.filter((s) => s <= f).length - 1);
  const accent = job.product.accent ?? '#7A1E2B';
  const card = job.card ?? { from: 0.6, to: 5.2 };
  const c = job.clips[i];
  // sizes or variants without their own colour ("" as hex, or all the same colour) show as plain labels, not circles
  const plainSwatches = !!job.swatches?.length && job.swatches.every(([hex]) => !hex || hex === job.swatches![0][0]);
  return (
    <AbsoluteFill style={{ backgroundColor: INK }}>
      {job.clips.map((clip, k) => (
        <Sequence key={clip.file} from={S[k]} durationInFrames={len(clip)} layout="none">
          <AbsoluteFill>
            <OffthreadVideo src={staticFile(`jobs/${job.slug}/${clip.file}`)} trimBefore={Math.round((clip.from ?? 0) * FPS)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </AbsoluteFill>
        </Sequence>
      ))}
      {/* captions: the current clip's words on its own clock */}
      {f < END && c.words?.length ? (
        <Captions f={f - S[i]} chunks={chunkPhrases(wordsBetween(c.words, c.from ?? 0, 99), 5, 24, job.keep ?? [])} />
      ) : null}
      {/* product card: under the captions, above TikTok's bottom bar */}
      {t > card.from && t < card.to ? (
        <div style={{ position: 'absolute', left: 60, right: 60, top: 1330, display: 'flex', justifyContent: 'center', opacity: Math.min(1, (t - card.from) / 0.3, (card.to - t) / 0.3) }}>
          <div style={{ background: 'rgba(246,242,234,0.94)', borderRadius: 22, padding: '18px 30px', textAlign: 'center', boxShadow: '0 10px 40px rgba(0,0,0,0.35)' }}>
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 44, color: accent }}>{job.product.title}</div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: '#2A2A2E', letterSpacing: '0.08em' }}>{job.product.subtitle}</div>
          </div>
        </div>
      ) : null}
      {/* colour / variant swatches during the last clip */}
      {job.swatches?.length && f >= S[S.length - 1] && f < END ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: plainSwatches ? 175 : 300, display: 'flex', justifyContent: 'center', gap: 22 }}>
          {job.swatches.map(([hex, name]) => plainSwatches ? (
            <div key={name} style={{ ...pill, fontSize: 40, padding: '12px 28px', background: 'rgba(246,242,234,0.94)', color: '#1A1A1E' }}>{name}</div>
          ) : (
            <div key={name} style={{ textAlign: 'center' }}>
              <div style={{ width: 96, height: 96, borderRadius: 48, background: hex, border: '5px solid rgba(255,255,255,0.9)', boxShadow: '0 6px 20px rgba(0,0,0,0.4)' }} />
              <div style={{ ...pill, fontSize: 24, padding: '6px 14px', marginTop: 10 }}>{name}</div>
            </div>
          ))}
        </div>
      ) : null}
      {f >= END ? (
        <AbsoluteFill style={{ background: 'rgba(8,9,11,0.88)', alignItems: 'center', justifyContent: 'center', textAlign: 'center', padding: 80 }}>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 64, color: '#F6F2EA', lineHeight: 1.2, whiteSpace: 'pre-line' }}>{job.end.title}</div>
          <div style={{ width: 90, height: 6, background: '#E0605A', margin: '30px 0' }} />
          <div style={{ fontFamily: SANS, fontWeight: 600, fontSize: 44, color: '#D8D2C8' }}>{job.end.line}</div>
        </AbsoluteFill>
      ) : null}
      {job.labels ? (
      <div style={{ position: 'absolute', left: 40, top: 150, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 12 }}>
        <div style={pill}><span style={{ fontSize: 26 }}>✦</span>{LABEL_AI}</div>
        <div style={{ ...pill, fontSize: 26, background: 'rgba(122,30,43,0.78)' }}>{LABEL_AFFILIATE}</div>
      </div>
      ) : null}
    </AbsoluteFill>
  );
};
