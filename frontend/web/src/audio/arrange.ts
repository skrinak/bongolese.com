import type { EncodedPhrase } from "../codec/frame";

export interface ArrangeOptions {
  bpm: number;
  swing: number;
  humanizeMs: number;
  seed: number;
}

export interface HitEvent {
  time: number;
  sound: "clave" | number;
  take: number;
  gain: number;
  slotIndex: number;
}

export interface Arrangement {
  events: HitEvent[];
  pulseSeconds: number;
  slotTimes: number[];
  duration: number;
  leadIn: number;
}

export const DEFAULT_ARRANGE: ArrangeOptions = { bpm: 112, swing: 0.08, humanizeMs: 4, seed: 1 };
export const MAX_SWING = 0.12;
export const LEAD_IN_SECONDS = 0.3;
export const TAIL_SECONDS = 0.9;
const CLAVE_GAIN = 0.62;
const STROKE_GAIN = 0.78;
const ACCENT_GAIN = 0.16;
const DOWNBEAT_GAIN = 0.08;

function rng(seed: number): () => number {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s >>>= 0;
    s ^= s >>> 17;
    s ^= s << 5;
    s >>>= 0;
    return s / 2 ** 32;
  };
}

export function pulseSeconds(bpm: number): number {
  return 60 / bpm / 4;
}

export function arrange(phrase: EncodedPhrase, options: ArrangeOptions, takesPerStroke: readonly number[], claveTakes: number): Arrangement {
  const random = rng(options.seed);
  const pulse = pulseSeconds(options.bpm);
  const accented = new Set<number>();
  phrase.tokens.forEach((t, i) => {
    if (t.text === "ˈ") accented.add(i + 1);
  });
  const events: HitEvent[] = [];
  const slotTimes: number[] = [];
  const roundRobin = new Map<string, number>();
  const nextTake = (key: string, count: number): number => {
    const n = roundRobin.get(key) ?? Math.floor(random() * Math.max(1, count));
    roundRobin.set(key, n + 1);
    return count > 0 ? n % count : 0;
  };
  for (const slot of phrase.slots) {
    const swingOffset = slot.index % 2 === 1 ? options.swing * pulse : 0;
    const jitter = ((random() * 2 - 1) * options.humanizeMs) / 1000;
    const time = LEAD_IN_SECONDS + slot.index * pulse + swingOffset + jitter;
    slotTimes.push(LEAD_IN_SECONDS + slot.index * pulse + swingOffset);
    if (slot.kind === "clave") {
      const downbeat = slot.pulse === 0 ? DOWNBEAT_GAIN : 0;
      events.push({ time, sound: "clave", take: nextTake("clave", claveTakes), gain: CLAVE_GAIN + downbeat + (random() - 0.5) * 0.06, slotIndex: slot.index });
      continue;
    }
    const stroke = slot.data?.stroke;
    if (stroke === undefined || stroke === null) continue;
    const accent = slot.data?.tokenIndex !== null && slot.data?.tokenIndex !== undefined && accented.has(slot.data.tokenIndex) ? ACCENT_GAIN : 0;
    const gain = STROKE_GAIN + accent + (random() - 0.5) * 0.14;
    events.push({ time, sound: stroke, take: nextTake(`s${stroke}`, takesPerStroke[stroke] ?? 1), gain, slotIndex: slot.index });
  }
  const duration = LEAD_IN_SECONDS + phrase.slots.length * pulse + TAIL_SECONDS;
  return { events, pulseSeconds: pulse, slotTimes, duration, leadIn: LEAD_IN_SECONDS };
}
