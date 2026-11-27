import type { DecodeResult, SlotObservation } from "../codec/frame";
import { analyse, buildTemplates, type Templates } from "./analysis";
import { browserFetchBytes, loadKit, type Kit } from "./kit";

export interface AnalysisRequest {
  id: number;
  base: string;
  sampleRate: number;
  samples: Float32Array;
}

export interface AnalysisSummary {
  id: number;
  failure: string | null;
  decode: DecodeResult | null;
  observations: SlotObservation[];
  hits: number;
  pulseSeconds: number | null;
  calibrated: boolean;
  seconds: number;
  error?: string;
}

let ready: Promise<{ kit: Kit; templates: Templates }> | null = null;

self.onmessage = (event: MessageEvent<AnalysisRequest>) => {
  const { id, base, sampleRate, samples } = event.data;
  ready ??= loadKit(browserFetchBytes(base)).then((kit) => ({ kit, templates: buildTemplates(kit) }));
  ready
    .then(({ templates }) => {
      const a = analyse({ sampleRate, samples }, templates);
      const summary: AnalysisSummary = {
        id,
        failure: a.failure,
        decode: a.decode,
        observations: a.observations,
        hits: a.onsets.length,
        pulseSeconds: a.pulseSeconds,
        calibrated: a.calibrated,
        seconds: samples.length / sampleRate,
      };
      self.postMessage(summary);
    })
    .catch((error: unknown) => {
      const summary: AnalysisSummary = {
        id,
        failure: null,
        decode: null,
        observations: [],
        hits: 0,
        pulseSeconds: null,
        calibrated: false,
        seconds: samples.length / sampleRate,
        error: error instanceof Error ? error.message : String(error),
      };
      self.postMessage(summary);
    });
};
