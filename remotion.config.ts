import { Config } from '@remotion/cli/config';

// JPEG frames keep temporary render files small (PNG frames need several GB for a 30 s video).
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
Config.setEntryPoint('src/index.ts');
