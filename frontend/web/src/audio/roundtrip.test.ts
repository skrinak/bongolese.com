import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { encodePhrase } from "../codec/frame";
import { timelines } from "../codec/timeline";
import { analyse, buildTemplates } from "./analysis";
import { arrange, DEFAULT_ARRANGE, MAX_SWING } from "./arrange";
import { loadKit, type Kit } from "./kit";
import { renderArrangement } from "./render";
import { encodeWav, parseWav, type PcmAudio } from "./wav";

const publicDir = fileURLToPath(new URL("../../public/", import.meta.url));

async function kit(): Promise<Kit> {
  return loadKit(async (path) => {
    const b = await readFile(`${publicDir}${path}`);
    return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  });
}

function noisy(audio: PcmAudio, snrDb: number, seed: number): PcmAudio {
  let s = seed;
  const rand = (): number => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 2 ** 32;
  };
  let power = 0;
  for (const x of audio.samples) power += x * x;
  power /= audio.samples.length;
  const sigma = Math.sqrt(power / 10 ** (snrDb / 10));
  const out = audio.samples.map((x) => {
    const g = Math.sqrt(-2 * Math.log(rand() + 1e-12)) * Math.cos(2 * Math.PI * rand());
    return 0.5 * x + 0.5 * sigma * g;
  });
  return { sampleRate: audio.sampleRate, samples: out };
}

const cases = [
  { language: "eng", ipa: "həˈloʊ ˈwɜːld", text: "Hello, world!" },
  { language: "spa", ipa: "ˈola ˈmundo", text: "Hola mundo" },
  { language: "yor", ipa: "ɓàwó ni", text: "Báwo ni" },
  { language: "arb", ipa: "marħaban", text: "مرحبا" },
  { language: "jpn", ipa: "koɲɲit͡ɕiwa", text: "こんにちは" },
  { language: "und", ipa: "ǀʰa ǃxóõ", text: null },
];

describe("digital round trip through audio", () => {
  it("decodes rendered phrases exactly for several languages and tempos", async () => {
    const k = await kit();
    const templates = buildTemplates(k);
    for (const [i, c] of cases.entries()) {
      const phrase = encodePhrase({ ipa: c.ipa, language: c.language, text: c.text });
      const options = { ...DEFAULT_ARRANGE, bpm: 92 + i * 7, swing: (i % 3) * 0.06, seed: 11 + i };
      const audio = renderArrangement(arrange(phrase, options, k.strokes.map((t) => t.length), k.clave.length), k);
      const decoded = parseWav(encodeWav(audio));
      const result = analyse(decoded, templates);
      expect(result.failure, c.language).toBeNull();
      expect(result.decode?.ok, `${c.language}: ${JSON.stringify(result.decode && !result.decode.ok ? result.decode.message : "")}`).toBe(true);
      if (result.decode?.ok) {
        expect(result.decode.language.language).toBe(c.language);
        expect(result.decode.ipa).toBe(c.ipa.normalize("NFC"));
        expect(result.decode.text).toBe(c.text);
      }
    }
  }, 60_000);

  it("decodes every language timeline at the swing limit", async () => {
    const k = await kit();
    const templates = buildTemplates(k);
    const failures: string[] = [];
    const started = performance.now();
    for (const [i, entry] of timelines().entries()) {
      const phrase = encodePhrase({ ipa: "ˈɛvɹi ˈθɪŋ ɪz ˈfaɪn", language: entry.language, text: "Everything is fine." });
      const options = { ...DEFAULT_ARRANGE, bpm: 90 + (i % 6) * 8, swing: MAX_SWING, seed: 101 + i };
      const audio = renderArrangement(arrange(phrase, options, k.strokes.map((t) => t.length), k.clave.length), k);
      const result = analyse(audio, templates);
      if (!result.decode?.ok || result.decode.text !== "Everything is fine." || result.decode.language.language !== entry.language) failures.push(entry.language);
    }
    console.log(`all timelines: ${((performance.now() - started) / timelines().length).toFixed(0)} ms per phrase`);
    expect(failures).toEqual([]);
  }, 300_000);

  it("survives added noise at 25 dB with a resampled 48 kHz copy", async () => {
    const k = await kit();
    const templates = buildTemplates(k);
    const phrase = encodePhrase({ ipa: "ˈɛvɹi ˈθɪŋ ɪz ˈfaɪn", language: "eng", text: "Everything is fine." });
    const audio = renderArrangement(arrange(phrase, DEFAULT_ARRANGE, k.strokes.map((t) => t.length), k.clave.length), k);
    const at48 = { sampleRate: 48000, samples: new Float32Array(Math.floor(audio.samples.length * 48000 / 44100)) };
    for (let i = 0; i < at48.samples.length; i++) at48.samples[i] = audio.samples[Math.floor(i * 44100 / 48000)] ?? 0;
    const result = analyse(noisy(at48, 25, 3), templates);
    expect(result.decode?.ok, result.decode && !result.decode.ok ? result.decode.message : (result.failure ?? "")).toBe(true);
    if (result.decode?.ok) expect(result.decode.text).toBe("Everything is fine.");
  }, 60_000);
});
