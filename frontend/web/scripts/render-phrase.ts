import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { analyse, buildTemplates } from "../src/audio/analysis";
import { arrange, DEFAULT_ARRANGE, MAX_SWING } from "../src/audio/arrange";
import { loadKit } from "../src/audio/kit";
import { renderArrangement } from "../src/audio/render";
import { encodeWav, parseWav } from "../src/audio/wav";
import { encodePhrase } from "../src/codec/frame";
import { timelineFor } from "../src/codec/timeline";

const USAGE = `Render a Bongolese phrase to WAV and verify it decodes exactly.

  npm run render-phrase -- --text "Hello, world!" --language eng --out hello.wav
  npm run render-phrase -- --verify hello.wav

Options:
  --text       the phrase (also sent as the exact-text section)
  --language   codebook language id (default eng)
  --ipa        IPA to use instead of asking the text-to-IPA service
  --g2p        text-to-IPA base URL (default $VITE_G2P_BASE_URL or the deployed service)
  --bpm        tempo, 90-130 (default ${DEFAULT_ARRANGE.bpm})
  --swing      swing, 0-${MAX_SWING} (default ${DEFAULT_ARRANGE.swing})
  --seed       arrangement seed (default ${DEFAULT_ARRANGE.seed})
  --out        WAV file to write
  --verify     decode an existing audio file (WAV) and report the result`;

const DEFAULT_G2P = "https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0";
const publicDir = fileURLToPath(new URL("../public/", import.meta.url));

async function kit() {
  return loadKit(async (path) => {
    const b = await readFile(`${publicDir}${path}`);
    return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
  });
}

async function toIpa(text: string, language: string, base: string): Promise<{ ipa: string; engine: string }> {
  const response = await fetch(`${base.replace(/\/$/, "")}/g2p`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, language }),
  });
  const body = (await response.json()) as { ipa?: string; engine?: string; engineVersion?: string; message?: string };
  if (!response.ok || !body.ipa) throw new Error(`text-to-IPA failed: ${body.message ?? response.status}`);
  return { ipa: body.ipa, engine: `${body.engine ?? "?"} ${body.engineVersion ?? ""}`.trim() };
}

async function verify(path: string): Promise<boolean> {
  const k = await kit();
  const bytes = await readFile(path);
  const audio = parseWav(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength));
  const result = analyse(audio, buildTemplates(k));
  const d = result.decode;
  if (!d?.ok) {
    console.error(`not decodable: ${result.failure ?? (d ? `${d.stage}: ${d.message}` : "no result")}`);
    return false;
  }
  console.log(JSON.stringify({ file: path, language: d.language.name, ipa: d.ipa, text: d.text, corrected: d.corrected, erasures: d.erasures, seconds: +(audio.samples.length / audio.sampleRate).toFixed(2) }, null, 2));
  return true;
}

async function main(): Promise<number> {
  const { values } = parseArgs({
    options: {
      text: { type: "string" },
      language: { type: "string", default: "eng" },
      ipa: { type: "string" },
      g2p: { type: "string" },
      bpm: { type: "string" },
      swing: { type: "string" },
      seed: { type: "string" },
      out: { type: "string" },
      verify: { type: "string" },
      help: { type: "boolean", default: false },
    },
  });
  if (values.help) {
    console.log(USAGE);
    return 0;
  }
  if (values.verify) return (await verify(values.verify)) ? 0 : 1;
  if (!values.text || !values.out) {
    console.error(USAGE);
    return 2;
  }
  const language = values.language;
  timelineFor(language);
  const g2p = values.ipa ? { ipa: values.ipa, engine: "supplied" } : await toIpa(values.text, language, values.g2p ?? process.env.VITE_G2P_BASE_URL ?? DEFAULT_G2P);
  const options = {
    ...DEFAULT_ARRANGE,
    ...(values.bpm ? { bpm: Number(values.bpm) } : {}),
    ...(values.swing ? { swing: Number(values.swing) } : {}),
    ...(values.seed ? { seed: Number(values.seed) } : {}),
  };
  if (options.bpm < 90 || options.bpm > 130) throw new Error("bpm must be 90-130");
  if (options.swing < 0 || options.swing > MAX_SWING) throw new Error(`swing must be 0-${MAX_SWING}`);
  const k = await kit();
  const phrase = encodePhrase({ ipa: g2p.ipa, language, text: values.text });
  const arrangement = arrange(phrase, options, k.strokes.map((t) => t.length), k.clave.length);
  const audio = renderArrangement(arrangement, k);
  const wav = encodeWav(audio);
  const check = analyse(parseWav(wav), buildTemplates(k)).decode;
  if (!check?.ok || check.text !== values.text) {
    console.error("refusing to write: the rendered phrase does not decode back to the exact text");
    return 1;
  }
  await writeFile(values.out, Buffer.from(wav));
  console.log(
    JSON.stringify(
      { out: values.out, language: phrase.language.name, timeline: phrase.language.pattern, ipa: g2p.ipa, ipaSource: g2p.engine, text: values.text, ...options, seconds: +arrangement.duration.toFixed(2), strokes: arrangement.events.length, decodedExactly: true },
      null,
      2,
    ),
  );
  return 0;
}

main().then(
  (code) => process.exit(code),
  (error: unknown) => {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(1);
  },
);
