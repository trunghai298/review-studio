import React from 'react';
import { Composition } from 'remotion';
import { ReviewVideo, reviewMetadata, ReviewJob } from './ReviewVideo';
import { UnboxingVideo, unboxMetadata, UnboxJob } from './UnboxingVideo';
import sample from '../public/jobs/sample-justdun-z12/job.json';
import sampleUnbox from '../public/jobs/sample-justdun-z12/job-unboxing.json';

// Two templates, one job.json per product (tools/render.py picks by "style"):
//   talking presenter: npx remotion render src/index.ts ReviewVideo out/<slug>-raw.mp4 --props=public/jobs/<slug>/job.json
//   fast-cut unboxing: npx remotion render src/index.ts UnboxingVideo out/<slug>-raw.mp4 --props=public/jobs/<slug>/job.json
export const Root: React.FC = () => (
  <>
    <Composition id="ReviewVideo" component={ReviewVideo} calculateMetadata={reviewMetadata}
      defaultProps={sample as ReviewJob} durationInFrames={900} fps={30} width={1080} height={1920} />
    <Composition id="UnboxingVideo" component={UnboxingVideo} calculateMetadata={unboxMetadata}
      defaultProps={sampleUnbox as UnboxJob} durationInFrames={540} fps={30} width={1080} height={1920} />
  </>
);
