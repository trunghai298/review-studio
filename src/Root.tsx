import React from 'react';
import { Composition } from 'remotion';
import { ReviewVideo, reviewMetadata, ReviewJob } from './ReviewVideo';
import sample from '../public/jobs/sample-justdun-z12/job.json';

// One template, one job.json per product:
//   npx remotion render src/index.ts ReviewVideo out/<slug>-raw.mp4 --props=public/jobs/<slug>/job.json
export const Root: React.FC = () => (
  <Composition id="ReviewVideo" component={ReviewVideo} calculateMetadata={reviewMetadata}
    defaultProps={sample as ReviewJob} durationInFrames={900} fps={30} width={1080} height={1920} />
);
