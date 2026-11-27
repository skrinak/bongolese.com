export type G2pEngine = "espeak-ng" | "epitran";

export interface G2pWord {
  text: string;
  ipa: string;
}

export interface G2pResponse {
  language: string;
  ipa: string;
  words: G2pWord[];
  engine: G2pEngine;
  engineVersion: string;
}

export interface G2pLanguage {
  language: string;
  engine: G2pEngine;
  code?: string;
  note?: string;
}

export type G2pErrorCode = "unsupported_language" | "empty_text" | "too_long" | "bad_request" | "engine_failed" | "unreachable";

export class G2pError extends Error {
  readonly code: G2pErrorCode;

  constructor(code: G2pErrorCode, message: string) {
    super(message);
    this.code = code;
  }
}

const BASE_URL = (import.meta.env.VITE_G2P_BASE_URL ?? "/api").replace(/\/$/, "");
const TIMEOUT_MS = 20_000;

async function request<T>(path: string, init: RequestInit, signal?: AbortSignal): Promise<T> {
  const timeout = AbortSignal.timeout(TIMEOUT_MS);
  const combined = signal ? AbortSignal.any([signal, timeout]) : timeout;
  let response: Response;
  try {
    response = await fetch(`${BASE_URL}${path}`, { ...init, signal: combined });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new G2pError("unreachable", "The text-to-IPA service could not be reached. You can still type IPA directly.");
  }
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const e = body as { error?: G2pErrorCode; message?: string } | null;
    throw new G2pError(e?.error ?? "engine_failed", e?.message ?? `The text-to-IPA service returned ${response.status}.`);
  }
  return body as T;
}

export function textToIpa(text: string, language: string, signal?: AbortSignal): Promise<G2pResponse> {
  return request<G2pResponse>(
    "/g2p",
    { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text, language }) },
    signal,
  );
}

export async function listG2pLanguages(signal?: AbortSignal): Promise<G2pLanguage[]> {
  const result = await request<{ languages: G2pLanguage[] }>("/g2p/languages", { method: "GET" }, signal);
  return result.languages;
}
