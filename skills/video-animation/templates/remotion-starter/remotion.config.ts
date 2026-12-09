import {Config} from '@remotion/cli/config';

// Render lama tidak pernah ditimpa: render ke nama versi baru (v1.1, v1.2, ...).
Config.setOverwriteOutput(false);
Config.setVideoImageFormat('jpeg');
