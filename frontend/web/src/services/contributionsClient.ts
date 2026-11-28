export interface Instrument {
  id: string;
  label: string;
}

export interface ContributionMeta {
  agreementVersion: string;
  agreementSha256: string;
  instrument: string;
  stroke: string;
  take: number;
  contributorName?: string;
  contributorEmail?: string;
  notes?: string;
  submissionId?: string;
}

interface UploadGrant {
  submissionId: string;
  key: string;
  upload: { url: string; fields: Record<string, string> };
}

export class ContributionError extends Error {
  readonly field: string | null;

  constructor(message: string, field: string | null = null) {
    super(message);
    this.field = field;
  }
}

const BASE_URL = import.meta.env.VITE_CONTRIBUTIONS_BASE_URL?.replace(/\/$/, "") ?? null;

export function contributionsAvailable(): boolean {
  return BASE_URL !== null && BASE_URL !== "";
}

export const ACCEPTED_AUDIO = ".wav,.flac,.aif,.aiff,.mp3,.m4a,.ogg,.webm,audio/*";

function contentTypeFor(file: File): string {
  if (file.type) return file.type;
  const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
  const byExt: Record<string, string> = { wav: "audio/wav", flac: "audio/flac", aif: "audio/aiff", aiff: "audio/aiff", mp3: "audio/mpeg", m4a: "audio/mp4", ogg: "audio/ogg", webm: "audio/webm" };
  return byExt[ext] ?? "application/octet-stream";
}

async function requestUpload(file: File, meta: ContributionMeta): Promise<UploadGrant> {
  if (!BASE_URL) throw new ContributionError("Uploads are not available in this copy of the app.");
  let response: Response;
  try {
    response = await fetch(`${BASE_URL}/contributions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...meta, consent: true, fileName: file.name, contentType: contentTypeFor(file), size: file.size }),
      signal: AbortSignal.timeout(20_000),
    });
  } catch {
    throw new ContributionError("The upload service could not be reached. Check your connection and try again.");
  }
  const body = (await response.json().catch(() => null)) as (UploadGrant & { message?: string; field?: string }) | null;
  if (!response.ok || !body) throw new ContributionError(body?.message ?? `The upload service returned ${response.status}.`, body?.field ?? null);
  return body;
}

function postFile(grant: UploadGrant, file: File, onProgress: (fraction: number) => void): Promise<void> {
  return new Promise((resolve, reject) => {
    const form = new FormData();
    for (const [k, v] of Object.entries(grant.upload.fields)) form.append(k, v);
    form.append("file", file);
    const xhr = new XMLHttpRequest();
    xhr.open("POST", grant.upload.url);
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(e.loaded / e.total);
    };
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) resolve();
      else reject(new ContributionError(`The file was refused by storage (${xhr.status}).`));
    };
    xhr.onerror = () => {
      reject(new ContributionError("The file upload failed. Check your connection and try again."));
    };
    xhr.send(form);
  });
}

export async function contribute(file: File, meta: ContributionMeta, onProgress: (fraction: number) => void): Promise<{ submissionId: string; key: string }> {
  const grant = await requestUpload(file, meta);
  await postFile(grant, file, onProgress);
  onProgress(1);
  return { submissionId: grant.submissionId, key: grant.key };
}
