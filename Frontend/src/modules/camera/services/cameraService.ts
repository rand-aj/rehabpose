import { CameraDevice, CameraSettings } from "../types/camera.types";

export const cameraService = {
  async getAvailableCameras(): Promise<CameraDevice[]> {
    if (typeof window === "undefined" || !navigator.mediaDevices?.enumerateDevices) {
      return [];
    }
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      return devices
        .filter((d) => d.kind === "videoinput")
        .map((d, index) => ({
          deviceId: d.deviceId,
          label: d.label || `Kamera ${index + 1}`,
        }));
    } catch (err) {
      console.error("Kamera aygıtları listelenemedi:", err);
      return [];
    }
  },

  async startStream(
    videoElement: HTMLVideoElement,
    settings: Partial<CameraSettings> = {}
  ): Promise<MediaStream> {
    if (typeof window === "undefined" || !navigator.mediaDevices?.getUserMedia) {
      throw new Error("Tarayıcınız kamera erişimini desteklemiyor.");
    }

    const constraints: MediaStreamConstraints = {
      audio: false,
      video: {
        width: { ideal: settings.width || 1280 },
        height: { ideal: settings.height || 720 },
        facingMode: settings.facingMode || "user",
        deviceId: settings.deviceId ? { exact: settings.deviceId } : undefined,
      },
    };

    const stream = await navigator.mediaDevices.getUserMedia(constraints);
    videoElement.srcObject = stream;
    await videoElement.play();
    return stream;
  },

  stopStream(stream: MediaStream | null, videoElement?: HTMLVideoElement | null): void {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
    }
    if (videoElement) {
      videoElement.srcObject = null;
    }
  },
};
