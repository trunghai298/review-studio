import React from 'react';
import { AbsoluteFill, CalculateMetadataFunction, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { INK, SANS } from './captions';

// Fast-cut unboxing template (style "unboxing" in job.json): no voice, ~1 s hands-only shots cut from a few Flow clips,
// one headline on top that switches to a "comment to get the link" line near the end, music added by
// tools/master_review.py. Clip sound is muted. No on-screen AI / affiliate labels (disclosure is done when posting).
//   npx remotion render src/index.ts UnboxingVideo out/<slug>-raw.mp4 --props=public/jobs/<slug>/job.json
// tools/render.py picks this composition when job.json has "style": "unboxing".

export type UnboxShot = { file: string; from: number; to: number; zoom?: number }; // seconds inside the clip
export type UnboxJob = {
  slug: string;
  style: 'unboxing';
  shots: UnboxShot[]; // in order; usually 10-16 shots of 0.7-1.6 s, 14-20 s in all
  headline: string; // e.g. "Áo khoác này hot quá trời 😳" (listing claims only)
  cta: { text: string; seconds?: number }; // e.g. 'Comment "MUA" để nhận link 👇', shown for the last `seconds` (default 4)
  push?: number; // slow push-in on every shot, 0 = none (default 0.06 = 6 %)
};

const FPS = 30;
const len = (s: UnboxShot) => Math.max(1, Math.round((s.to - s.from) * FPS));
const total = (job: UnboxJob) => job.shots.reduce((a, s) => a + len(s), 0);

export const unboxMetadata: CalculateMetadataFunction<UnboxJob> = ({ props }) => ({ durationInFrames: total(props), props });

const OUTLINE: React.CSSProperties = { WebkitTextStroke: '10px rgba(6,7,9,0.95)', paintOrder: 'stroke fill' };

const TopText: React.FC<{ text: string; appearAt: number }> = ({ text, appearAt }) => {
  const f = useCurrentFrame();
  const k = Math.min(1, Math.max(0, (f - appearAt) / 5));
  return (
    <div style={{ position: 'absolute', left: 70, right: 70, top: 300, textAlign: 'center', opacity: k, transform: `scale(${0.92 + 0.08 * k})` }}>
      <span style={{ ...OUTLINE, fontFamily: SANS, fontWeight: 800, fontSize: 66, lineHeight: 1.22, color: '#FFFFFF', filter: 'drop-shadow(0 6px 14px rgba(0,0,0,0.45))' }}>{text}</span>
    </div>
  );
};

export const UnboxingVideo: React.FC<UnboxJob> = (job) => {
  const f = useCurrentFrame();
  const END = total(job);
  const ctaFrom = END - Math.round((job.cta.seconds ?? 4) * FPS);
  const push = job.push ?? 0.06;
  let at = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: INK }}>
      {job.shots.map((s, i) => {
        const from = at; at += len(s);
        const local = f - from;
        const scale = (s.zoom ?? 1) * (1 + push * Math.min(1, Math.max(0, local / len(s))));
        return (
          <Sequence key={i} from={from} durationInFrames={len(s)} layout="none">
            <AbsoluteFill style={{ transform: `scale(${scale})` }}>
              <OffthreadVideo muted src={staticFile(`jobs/${job.slug}/${s.file}`)} trimBefore={Math.round(s.from * FPS)}
                style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </AbsoluteFill>
          </Sequence>
        );
      })}
      {f < ctaFrom ? <TopText key="h" text={job.headline} appearAt={0} /> : <TopText key="c" text={job.cta.text} appearAt={ctaFrom} />}
    </AbsoluteFill>
  );
};
