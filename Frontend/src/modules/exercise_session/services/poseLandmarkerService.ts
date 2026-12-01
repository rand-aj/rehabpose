/**
 * Client-side MediaPipe Pose Landmarker using @mediapipe/tasks-vision.
 *
 * Runs entirely in the browser — extracts 33 pose landmarks from a video
 * element and returns them in normalized coordinates compatible with the
 * backend Landmark2D model.
 */

import {
  PoseLandmarker,
  FilesetResolver,
  type PoseLandmarkerResult,
} from "@mediapipe/tasks-vision";

export interface NormalizedLandmark {
  index: number;
  x: number;
  y: number;
  z: number;
  visibility: number;
}

let poseLandmarker: PoseLandmarker | null = null;
let initPromise: Promise<PoseLandmarker> | null = null;

/**
 * Initialize the PoseLandmarker (singleton, safe to call multiple times).
 * Downloads the model on first call (~4 MB lite model).
 */
export async function initPoseLandmarker(): Promise<PoseLandmarker> {
  if (poseLandmarker) return poseLandmarker;
  if (initPromise) return initPromise;

  initPromise = (async () => {
    const vision = await FilesetResolver.forVisionTasks(
      "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
    );
    const landmarker = await PoseLandmarker.createFromOptions(vision, {
      baseOptions: {
        modelAssetPath:
          "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task",
        delegate: "GPU",
      },
      runningMode: "VIDEO",
      numPoses: 1,
      minPoseDetectionConfidence: 0.5,
      minPosePresenceConfidence: 0.5,
      minTrackingConfidence: 0.5,
    });
    poseLandmarker = landmarker;
    return landmarker;
  })();

  return initPromise;
}

/**
 * Run pose detection on a single video frame.
 * Returns an array of 33 NormalizedLandmark objects, or null if no pose found.
 */
export function detectPose(
  video: HTMLVideoElement,
  timestampMs: number
): NormalizedLandmark[] | null {
  if (!poseLandmarker) return null;
  if (video.readyState < 2 || video.videoWidth === 0) return null;

  let result: PoseLandmarkerResult;
  try {
    result = poseLandmarker.detectForVideo(video, timestampMs);
  } catch {
    return null;
  }

  if (
    !result.landmarks ||
    result.landmarks.length === 0 ||
    result.landmarks[0].length === 0
  ) {
    return null;
  }

  const normalizedLandmarks = result.landmarks[0];

  return normalizedLandmarks.map((lm, index) => ({
    index,
    x: lm.x,
    y: lm.y,
    z: lm.z ?? 0,
    visibility: lm.visibility ?? 0.0,
  }));
}

/**
 * Clean up resources when done.
 */
export function disposePoseLandmarker(): void {
  if (poseLandmarker) {
    poseLandmarker.close();
    poseLandmarker = null;
    initPromise = null;
  }
}
