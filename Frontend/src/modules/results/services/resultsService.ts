import type { SessionResultData } from "../types/results.types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000/api";

export async function fetchSessionResults(
  sessionId: string
): Promise<SessionResultData> {
  const res = await fetch(`${API_URL}/results/${sessionId}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? `Sonuçlar alınamadı (${res.status})`);
  }
  return res.json();
}
