import { CALL, decodeObservations, type DecodeResult, type SlotObservation } from "../codec/frame";
import { isClavePulse } from "../codec/timeline";
import { FFT_SIZE, HOP, MEL_BANDS, logMelSpectrogram, melPowerFrame } from "./dsp";
import type { Kit } from "./kit";
import { resample, type PcmAudio } from "./wav";

export const ANALYSIS_RATE = 44100;
const FEATURE_FRAMES = 12;
const FEATURE_PRE = 128;
const MIN_PULSE = 0.07;
const MAX_PULSE = 0.3;
const MIN_SCORE = 0.35;
const MAX_START_CANDIDATES = 24;

export type Label = "clave" | number;

export interface Templates {
  byLabel: Map<Label, Float32Array[]>;
  latency: Map<Label, number>;
}

export interface Onset {
  sample: number;
  detectedTime: number;
  time: number;
  strength: number;
  feature: Float32Array;
  label: Label;
  score: number;
  margin: number;
}

export interface Analysis {
  onsets: Onset[];
  pulseSeconds: number | null;
  startTime: number | null;
  slotTimes: number[];
  observations: SlotObservation[];
  decode: DecodeResult | null;
  failure: string | null;
  calibrated: boolean;
}

function feature(samples: Float32Array, onset: number): Float32Array {
  const v = new Float32Array(FEATURE_FRAMES * MEL_BANDS);
  const before = new Float32Array(MEL_BANDS);
  melPowerFrame(samples, onset - FEATURE_PRE - FFT_SIZE, ANALYSIS_RATE, before);
  for (let f = 0; f < FEATURE_FRAMES; f++) melPowerFrame(samples, onset - FEATURE_PRE + f * HOP, ANALYSIS_RATE, v, f * MEL_BANDS);
  let top = 0;
  for (let i = 0; i < v.length; i++) {
    const added = Math.max(0, (v[i] ?? 0) - (before[i % MEL_BANDS] ?? 0));
    v[i] = added;
    top = Math.max(top, added);
  }
  const floor = top * 1e-6 + 1e-12;
  for (let i = 0; i < v.length; i++) v[i] = 10 * Math.log10((v[i] ?? 0) + floor);
  let mean = 0;
  for (const x of v) mean += x;
  mean /= v.length;
  let norm = 0;
  for (let i = 0; i < v.length; i++) {
    const x = Math.max(-60, (v[i] ?? 0) - mean);
    v[i] = x;
    norm += x * x;
  }
  norm = Math.sqrt(norm) || 1;
  for (let i = 0; i < v.length; i++) v[i] = (v[i] ?? 0) / norm;
  return v;
}

function cosine(a: Float32Array, b: Float32Array): number {
  let s = 0;
  for (let i = 0; i < a.length; i++) s += (a[i] ?? 0) * (b[i] ?? 0);
  return s;
}

function isolatedOnset(take: Float32Array): { feature: Float32Array; latency: number } {
  const pad = Math.round(0.2 * ANALYSIS_RATE);
  const padded = new Float32Array(take.length + 2 * pad);
  padded.set(take, pad);
  const found = detectOnsets(padded);
  const first = found.reduce<{ sample: number; strength: number } | null>((best, o) => (best && best.strength >= o.strength * 0.5 ? best : best ?? o), null);
  const at = first ? first.sample : pad;
  return { feature: feature(padded, at), latency: (at - pad) / ANALYSIS_RATE };
}

export function buildTemplates(kit: Kit): Templates {
  if (kit.sampleRate !== ANALYSIS_RATE) throw new Error(`kit must be ${ANALYSIS_RATE} Hz`);
  const byLabel = new Map<Label, Float32Array[]>();
  const latency = new Map<Label, number>();
  const addLabel = (label: Label, takes: Float32Array[]): void => {
    const results = takes.map(isolatedOnset);
    byLabel.set(label, results.map((r) => r.feature));
    latency.set(label, median(results.map((r) => r.latency)));
  };
  kit.strokes.forEach((takes, i) => { addLabel(i, takes); });
  addLabel("clave", kit.clave);
  return { byLabel, latency };
}

function classify(v: Float32Array, templates: Templates): { label: Label; score: number; margin: number } {
  let best: Label = "clave";
  let bestScore = -Infinity;
  let second = -Infinity;
  for (const [label, list] of templates.byLabel) {
    let score = -Infinity;
    for (const t of list) score = Math.max(score, cosine(v, t));
    if (score > bestScore) {
      second = bestScore;
      bestScore = score;
      best = label;
    } else if (score > second) second = score;
  }
  return { label: best, score: bestScore, margin: bestScore - second };
}

function median(values: number[]): number {
  if (values.length === 0) return 0;
  const s = [...values].sort((a, b) => a - b);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? (s[m] ?? 0) : ((s[m - 1] ?? 0) + (s[m] ?? 0)) / 2;
}

function refineOnset(samples: Float32Array, frame: number): number {
  const lo = Math.max(0, (frame - 2) * HOP);
  const hi = Math.min(samples.length, (frame + 1) * HOP + FFT_SIZE);
  const width = Math.max(1, Math.round(0.001 * ANALYSIS_RATE));
  const env = new Float32Array(hi - lo);
  let acc = 0;
  for (let i = lo; i < hi; i++) {
    const x = (samples[i] ?? 0) ** 2;
    acc += x;
    if (i - width >= lo) acc -= (samples[i - width] ?? 0) ** 2;
    env[i - lo] = Math.sqrt(Math.max(0, acc) / width);
  }
  let peak = 0;
  for (let i = 1; i < env.length; i++) if ((env[i] ?? 0) > (env[peak] ?? 0)) peak = i;
  const searchFrom = Math.max(0, peak - Math.round(0.02 * ANALYSIS_RATE));
  let base = Infinity;
  for (let i = searchFrom; i <= peak; i++) base = Math.min(base, env[i] ?? 0);
  const threshold = base + 0.2 * ((env[peak] ?? 0) - base);
  for (let i = searchFrom; i <= peak; i++) if ((env[i] ?? 0) >= threshold) return lo + i;
  return lo + peak;
}

export function detectOnsets(samples: Float32Array): { sample: number; strength: number }[] {
  const { frames } = logMelSpectrogram(samples, ANALYSIS_RATE);
  const flux = new Float32Array(frames.length);
  const energy = new Float32Array(frames.length);
  for (let t = 0; t < frames.length; t++) {
    const cur = frames[t];
    const prev = frames[t - 1];
    const prev2 = frames[t - 2];
    if (!cur) continue;
    let e = 0;
    let f = 0;
    for (let b = 0; b < MEL_BANDS; b++) {
      const c = cur[b] ?? 0;
      e = Math.max(e, c);
      if (prev) {
        const ref = Math.max(prev[b] ?? -100, prev2?.[b] ?? -100);
        f += Math.max(0, c - ref);
      }
    }
    flux[t] = f;
    energy[t] = e;
  }
  const floor = median(Array.from(energy)) ;
  const window = Math.round(0.5 * ANALYSIS_RATE / HOP);
  const peakRadius = Math.max(2, Math.round(0.04 * ANALYSIS_RATE / HOP));
  const fluxValues = Array.from(flux);
  const sorted = [...fluxValues].sort((a, b) => a - b);
  const globalScale = sorted[Math.floor(sorted.length * 0.95)] ?? 1;
  const found: { sample: number; strength: number }[] = [];
  for (let t = 1; t < flux.length - 1; t++) {
    const f = flux[t] ?? 0;
    let isPeak = true;
    for (let d = -peakRadius; d <= peakRadius && isPeak; d++) {
      if (d !== 0 && (flux[t + d] ?? 0) > f) isPeak = false;
    }
    if (!isPeak) continue;
    const local = fluxValues.slice(Math.max(0, t - window), t + window);
    const threshold = median(local) + 0.18 * globalScale;
    if (f < threshold) continue;
    if ((energy[t] ?? 0) < floor - 30) continue;
    found.push({ sample: refineOnset(samples, t), strength: f });
  }
  return found;
}

interface Grid {
  start: number;
  pulse: number;
  swing: number;
  slots: number[];
}

function expectedTime(grid: Grid, k: number): number {
  return grid.start + k * grid.pulse + (k % 2 === 1 ? grid.swing : 0);
}

function fitGrid(onsets: Onset[], startIndex: number, pulseGuess: number): Grid {
  let a = onsets[startIndex]?.time ?? 0;
  let b = pulseGuess;
  let n = 0;
  let sk = 0;
  let st = 0;
  let skk = 0;
  let skt = 0;
  const add = (k: number, t: number): void => {
    n++;
    sk += k;
    st += t;
    skk += k * k;
    skt += k * t;
    const den = n * skk - sk * sk;
    if (n >= 3 && den > 0) {
      b = (n * skt - sk * st) / den;
      a = (st - b * sk) / n;
    }
  };
  add(0, a);
  for (let i = startIndex + 1; i < onsets.length; i++) {
    const t = onsets[i]?.time ?? 0;
    const k = Math.round((t - a) / b);
    if (k <= 0) continue;
    if (Math.abs(t - (a + k * b)) < 0.25 * b) add(k, t);
  }
  const residual = (parity: number): number[] => {
    const out: number[] = [];
    for (let i = startIndex; i < onsets.length; i++) {
      const t = onsets[i]?.time ?? 0;
      const k = Math.round((t - a) / b);
      const r = t - (a + k * b);
      if (k >= 0 && k % 2 === parity && Math.abs(r) < 0.3 * b) out.push(r);
    }
    return out;
  };
  const swing = Math.max(0, Math.min(0.3 * b, median(residual(1)) - median(residual(0))));
  const shift = swing / 2;
  const slots = onsets.map((o, i) => {
    if (i < startIndex) return -1;
    const base = Math.round((o.time - a + shift) / b);
    const candidates = [base - 1, base, base + 1].filter((k) => k >= 0);
    let bestK = base;
    let bestErr = Infinity;
    for (const k of candidates) {
      const err = Math.abs(o.time - (a - shift + k * b + (k % 2 === 1 ? swing : 0)));
      if (err < bestErr) {
        bestErr = err;
        bestK = k;
      }
    }
    return bestK;
  });
  return { start: a - shift, pulse: b, swing, slots };
}

function estimatePulse(onsets: Onset[]): number | null {
  const gaps: number[] = [];
  for (let i = 1; i < onsets.length; i++) {
    const d = (onsets[i]?.time ?? 0) - (onsets[i - 1]?.time ?? 0);
    if (d > 0.5 * MIN_PULSE && d <= 4 * MAX_PULSE) gaps.push(d);
  }
  if (gaps.length < 8) return null;
  const scores: { pulse: number; score: number }[] = [];
  for (let pulse = MIN_PULSE; pulse <= MAX_PULSE; pulse += 0.0002) {
    let score = 0;
    for (const d of gaps) score += Math.cos((2 * Math.PI * d) / pulse);
    scores.push({ pulse, score: score / gaps.length });
  }
  const top = Math.max(...scores.map((x) => x.score));
  if (top < 0.2) return null;
  const peaks = scores.filter((x, i) => x.score >= 0.8 * top && x.score >= (scores[i - 1]?.score ?? -Infinity) && x.score >= (scores[i + 1]?.score ?? -Infinity));
  const largest = peaks.reduce<{ pulse: number; score: number } | null>((a, b) => (!a || b.pulse > a.pulse ? b : a), null);
  return largest ? largest.pulse : null;
}

function observationsFor(onsets: Onset[], grid: Grid): SlotObservation[] {
  const last = Math.max(-1, ...grid.slots);
  const chosen = new Array<Onset | null>(last + 1).fill(null);
  onsets.forEach((o, i) => {
    const k = grid.slots[i] ?? -1;
    if (k < 0 || o.score < MIN_SCORE) return;
    const current = chosen[k];
    if (!current || o.strength > current.strength) chosen[k] = o;
  });
  return chosen.map((o): SlotObservation => {
    if (!o) return { kind: "rest" };
    return o.label === "clave" ? { kind: "clave", confidence: o.margin } : { kind: "stroke", stroke: o.label, confidence: o.margin };
  });
}

function labelAll(onsets: Onset[], templates: Templates): void {
  for (const o of onsets) {
    const c = classify(o.feature, templates);
    o.label = c.label;
    o.score = c.score;
    o.margin = c.margin;
    o.time = o.detectedTime - (templates.latency.get(c.label) ?? 0);
  }
  onsets.sort((x, y) => x.time - y.time);
}

interface Alignment {
  grid: Grid;
  observations: SlotObservation[];
  decode: DecodeResult;
}

function rank(d: DecodeResult): number {
  return (d.ok ? 1000 : 0) + d.callMatches;
}

function alignmentCandidates(onsets: Onset[], pulseGuess: number): Alignment[] {
  const claveStarts = onsets
    .map((o, i) => ({ o, i }))
    .filter(({ o }) => o.label === "clave")
    .slice(0, MAX_START_CANDIDATES)
    .map(({ i }) => i);
  const starts = [...new Set([...onsets.slice(0, 6).map((_, i) => i), ...claveStarts])];
  return starts
    .map((s) => {
      const grid = fitGrid(onsets, s, pulseGuess);
      const observations = observationsFor(onsets, grid);
      return { grid, observations, decode: decodeObservations(observations) };
    })
    .sort((a, b) => rank(b.decode) - rank(a.decode));
}

const JITTER_OFFSETS_MS = [-4, 0, 4];

interface SlotReading {
  observation: SlotObservation;
  feature: Float32Array | null;
}

type SlotFeatures = (Float32Array[] | null)[];

function slotFeatures(samples: Float32Array, onsets: Onset[], grid: Grid): SlotFeatures {
  const last = Math.max(-1, ...grid.slots);
  const occupied = new Array<boolean>(last + 1).fill(false);
  onsets.forEach((o, i) => {
    const k = grid.slots[i] ?? -1;
    if (k >= 0 && o.score >= MIN_SCORE) occupied[k] = true;
  });
  return occupied.map((hit, k) =>
    hit ? JITTER_OFFSETS_MS.map((ms) => feature(samples, Math.round((expectedTime(grid, k) + ms / 1000) * ANALYSIS_RATE))) : null,
  );
}

function slotReadings(features: SlotFeatures, templates: Templates): SlotReading[] {
  return features.map((options): SlotReading => {
    if (!options) return { observation: { kind: "rest" }, feature: null };
    let best: { v: Float32Array; label: Label; score: number; margin: number } | null = null;
    for (const v of options) {
      const c = classify(v, templates);
      if (!best || c.score > best.score) best = { v, ...c };
    }
    if (!best) return { observation: { kind: "rest" }, feature: null };
    const observation: SlotObservation =
      best.label === "clave" ? { kind: "clave", confidence: best.margin } : { kind: "stroke", stroke: best.label, confidence: best.margin };
    return { observation, feature: best.v };
  });
}

function calibrateFromSlots(readings: SlotReading[], decode: DecodeResult, base: Templates): Templates | null {
  const language = decode.language;
  if (!language) return null;
  const byLabel = new Map<Label, Float32Array[]>();
  for (const [label, list] of base.byLabel) byLabel.set(label, [...list]);
  let callIndex = 0;
  let added = 0;
  for (let k = 0; k < readings.length && callIndex < CALL.length; k++) {
    const clave = isClavePulse(language, k % language.pulses);
    const f = readings[k]?.feature ?? null;
    if (k < language.pulses) {
      if (clave && f) byLabel.get("clave")?.push(f);
      continue;
    }
    if (clave) continue;
    if (f) {
      byLabel.get(callIndex)?.push(f);
      added++;
    }
    callIndex++;
  }
  return added >= CALL.length / 2 ? { byLabel, latency: base.latency } : null;
}

export function analyse(input: PcmAudio, templates: Templates): Analysis {
  const audio = resample(input, ANALYSIS_RATE);
  let peak = 0;
  for (const x of audio.samples) peak = Math.max(peak, Math.abs(x));
  const samples = peak > 0 ? audio.samples.map((x) => x / peak) : audio.samples;
  const raw = detectOnsets(samples);
  const onsets: Onset[] = raw.map((r) => ({
    sample: r.sample,
    detectedTime: r.sample / ANALYSIS_RATE,
    time: r.sample / ANALYSIS_RATE,
    strength: r.strength,
    feature: feature(samples, r.sample),
    label: "clave",
    score: 0,
    margin: 0,
  }));
  labelAll(onsets, templates);
  const empty = (failure: string): Analysis => ({ onsets, pulseSeconds: null, startTime: null, slotTimes: [], observations: [], decode: null, failure, calibrated: false });
  if (onsets.length < 24) return empty(`Only ${onsets.length} drum hits were detected; a phrase has at least ${CALL.length + 18}.`);
  const pulseGuess = estimatePulse(onsets);
  if (pulseGuess === null) return empty("The hits are not evenly spaced enough to find the beat.");
  const candidates = alignmentCandidates(onsets, pulseGuess).slice(0, 3);
  if (candidates.length === 0) return empty("No clave downbeat was found, so the phrase start is unknown.");
  let chosen: { grid: Grid; readings: SlotReading[]; decode: DecodeResult; calibrated: boolean } | null = null;
  for (const candidate of candidates) {
    const features = slotFeatures(samples, onsets, candidate.grid);
    let readings = slotReadings(features, templates);
    let decode = decodeObservations(readings.map((r) => r.observation));
    let calibrated = false;
    const tuned = calibrateFromSlots(readings, decode, templates);
    if (tuned) {
      const second = slotReadings(features, tuned);
      const secondDecode = decodeObservations(second.map((r) => r.observation));
      if (secondDecode.ok || !decode.ok) {
        readings = second;
        decode = secondDecode;
        calibrated = true;
      }
    }
    if (!chosen || rank(decode) > rank(chosen.decode)) chosen = { grid: candidate.grid, readings, decode, calibrated };
    if (decode.ok) break;
  }
  if (!chosen) return empty("No clave downbeat was found, so the phrase start is unknown.");
  const { grid, readings, decode, calibrated } = chosen;
  const observations = readings.map((r) => r.observation);
  return {
    onsets,
    pulseSeconds: grid.pulse,
    startTime: grid.start,
    slotTimes: observations.map((_, k) => expectedTime(grid, k)),
    observations,
    decode,
    failure: null,
    calibrated,
  };
}
