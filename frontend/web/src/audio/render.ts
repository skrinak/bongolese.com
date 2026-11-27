import type { Arrangement } from "./arrange";
import type { Kit } from "./kit";
import type { PcmAudio } from "./wav";

export function renderArrangement(arrangement: Arrangement, kit: Kit): PcmAudio {
  const sr = kit.sampleRate;
  const out = new Float32Array(Math.ceil(arrangement.duration * sr));
  for (const e of arrangement.events) {
    const source = e.sound === "clave" ? kit.clave[e.take] : kit.strokes[e.sound]?.[e.take];
    if (!source) continue;
    const start = Math.max(0, Math.round(e.time * sr));
    const end = Math.min(out.length, start + source.length);
    for (let i = start; i < end; i++) out[i] = (out[i] ?? 0) + (source[i - start] ?? 0) * e.gain;
  }
  for (let i = 0; i < out.length; i++) out[i] = Math.tanh((out[i] ?? 0) * 1.1) * 0.92;
  return { sampleRate: sr, samples: out };
}
