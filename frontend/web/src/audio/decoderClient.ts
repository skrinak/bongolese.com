import type { AnalysisRequest, AnalysisSummary } from "./analysis.worker";
import type { PcmAudio } from "./wav";

let worker: Worker | null = null;
let nextId = 1;
const pending = new Map<number, (summary: AnalysisSummary) => void>();

function getWorker(): Worker {
  if (worker) return worker;
  const w = new Worker(new URL("./analysis.worker.ts", import.meta.url), { type: "module" });
  w.onmessage = (event: MessageEvent<AnalysisSummary>) => {
    const resolve = pending.get(event.data.id);
    pending.delete(event.data.id);
    resolve?.(event.data);
  };
  worker = w;
  return w;
}

export function decodeAudio(audio: PcmAudio): Promise<AnalysisSummary> {
  const id = nextId++;
  const samples = new Float32Array(audio.samples);
  const request: AnalysisRequest = { id, base: new URL(import.meta.env.BASE_URL, window.location.href).href, sampleRate: audio.sampleRate, samples };
  return new Promise((resolve) => {
    pending.set(id, resolve);
    getWorker().postMessage(request, [samples.buffer]);
  });
}
