import { parseWav, resample } from "./wav";

export interface KitTakeInfo {
  file: string;
  source: string;
}

export interface KitStrokeInfo {
  index: number;
  id: string;
  label: string;
  family: string;
  role: string;
  choked: boolean;
  takes: KitTakeInfo[];
}

export interface KitManifest {
  version: string;
  sampleRate: number;
  source: string;
  selection: string;
  strokes: KitStrokeInfo[];
  timeline: { id: string; label: string; takes: KitTakeInfo[] };
}

export interface Kit {
  manifest: KitManifest;
  sampleRate: number;
  strokes: Float32Array[][];
  clave: Float32Array[];
}

export type FetchBytes = (path: string) => Promise<ArrayBuffer>;

export const KIT_PATH = "kit/v0";

export async function loadKit(fetchBytes: FetchBytes): Promise<Kit> {
  const manifestBytes = await fetchBytes(`${KIT_PATH}/kit.json`);
  const manifest = JSON.parse(new TextDecoder().decode(manifestBytes)) as KitManifest;
  const sampleRate = manifest.sampleRate;
  const load = async (take: KitTakeInfo): Promise<Float32Array> => {
    const audio = resample(parseWav(await fetchBytes(`${KIT_PATH}/${take.file}`)), sampleRate);
    return audio.samples;
  };
  const strokes = await Promise.all(manifest.strokes.map((s) => Promise.all(s.takes.map(load))));
  const clave = await Promise.all(manifest.timeline.takes.map(load));
  return { manifest, sampleRate, strokes, clave };
}

export function browserFetchBytes(base: string): FetchBytes {
  return async (path) => {
    const response = await fetch(`${base}${path}`);
    if (!response.ok) throw new Error(`could not load ${path}: ${response.status}`);
    return response.arrayBuffer();
  };
}
