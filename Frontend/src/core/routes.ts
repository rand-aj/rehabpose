export const ROUTES = {
  HOME: "/",
  EXERCISES: "/exercises",
  INSTRUCTIONS: "/instructions",
  CALIBRATION: "/calibration",
  CAMERA: "/camera",
  SESSION: "/session",
  RESULTS: "/results",
} as const;

export type AppRoute = (typeof ROUTES)[keyof typeof ROUTES];
