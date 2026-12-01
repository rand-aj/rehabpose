import { PersonalizedCalibrationProfile } from "../types/calibration.types";

const CALIBRATION_STORAGE_KEY = "rehabpose_calibration_profile";

export const calibrationService = {
  saveProfile(profile: PersonalizedCalibrationProfile): void {
    if (typeof window !== "undefined") {
      localStorage.setItem(CALIBRATION_STORAGE_KEY, JSON.stringify(profile));
    }
  },

  getProfile(): PersonalizedCalibrationProfile | null {
    if (typeof window !== "undefined") {
      const data = localStorage.getItem(CALIBRATION_STORAGE_KEY);
      if (data) {
        try {
          return JSON.parse(data);
        } catch {
          return null;
        }
      }
    }
    return null;
  },

  clearProfile(): void {
    if (typeof window !== "undefined") {
      localStorage.removeItem(CALIBRATION_STORAGE_KEY);
    }
  },
};
