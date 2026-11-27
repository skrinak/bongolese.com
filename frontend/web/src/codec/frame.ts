import { crc16, languageCheck } from "./checksum";
import { ReedSolomonError, rsDecode, rsEncode } from "./reedSolomon";
import { SPACE, bytesToIpa, tokenizeIpa, type IpaToken } from "./symbols";
import { isClavePulse, timelineFor, timelines, type TimelineEntry } from "./timeline";

export const CODEC_VERSION = 1;
export const STROKE_COUNT = 16;
export const CALL: readonly number[] = Array.from({ length: STROKE_COUNT }, (_, i) => i);
export const HEADER_LENGTH = 5;
export const HEADER_PARITY = 4;
export const MAX_BLOCK_DATA = 191;
const FLAG_EXACT_TEXT = 0x01;
const MIN_CALL_MATCHES = 10;

export type Region = "call" | "header" | "body" | "fill" | "check";

export interface DataStroke {
  stroke: number | null;
  region: Region;
  byteIndex: number;
  tokenIndex: number | null;
}

export interface Slot {
  index: number;
  cycle: number;
  pulse: number;
  kind: "clave" | "data";
  data: DataStroke | null;
}

export interface EncodeInput {
  ipa: string;
  language: string;
  text?: string | null;
}

export interface EncodedPhrase {
  language: TimelineEntry;
  tokens: IpaToken[];
  body: number[];
  fill: number[];
  headerBlock: number[];
  payload: number[];
  dataStrokes: DataStroke[];
  slots: Slot[];
}

export class EncodeError extends Error {}

export function parityFor(length: number): number {
  return Math.min(64, Math.max(6, 2 * Math.ceil(length / 6)));
}

export function blockLayout(messageLength: number): { data: number; parity: number }[] {
  const blocks: { data: number; parity: number }[] = [];
  for (let start = 0; start < messageLength; start += MAX_BLOCK_DATA) {
    const data = Math.min(MAX_BLOCK_DATA, messageLength - start);
    blocks.push({ data, parity: parityFor(data) });
  }
  return blocks;
}

function nibbles(byte: number): [number, number] {
  return [(byte >> 4) & 0x0f, byte & 0x0f];
}

function schedule(entry: TimelineEntry, dataStrokes: DataStroke[]): Slot[] {
  const slots: Slot[] = [];
  const n = entry.pulses;
  let next = 0;
  let cycle = 0;
  const push = (cycleIndex: number, pulse: number, withData: boolean): void => {
    const clave = isClavePulse(entry, pulse);
    let data: DataStroke | null = null;
    if (!clave && withData && next < dataStrokes.length) {
      data = dataStrokes[next] ?? null;
      next++;
    }
    slots.push({ index: slots.length, cycle: cycleIndex, pulse, kind: clave ? "clave" : "data", data });
  };
  for (let p = 0; p < n; p++) push(cycle, p, false);
  cycle++;
  while (next < dataStrokes.length) {
    for (let p = 0; p < n; p++) push(cycle, p, true);
    cycle++;
  }
  for (let p = 0; p < n; p++) push(cycle, p, false);
  return slots;
}

export function encodePhrase(input: EncodeInput): EncodedPhrase {
  const language = timelineFor(input.language);
  const tokens = tokenizeIpa(input.ipa);
  const body: number[] = [];
  const tokenOfByte: number[] = [];
  tokens.forEach((t, ti) => {
    for (const b of t.bytes) {
      body.push(b);
      tokenOfByte.push(ti);
    }
  });
  if (body.length === 0) throw new EncodeError("There is no IPA to encode.");
  if (body.length > 255) throw new EncodeError(`The IPA is ${body.length} bytes; the limit is 255.`);
  const fill = input.text ? Array.from(new TextEncoder().encode(input.text)) : [];
  if (fill.length > 255) throw new EncodeError(`The exact text is ${fill.length} bytes; the limit is 255.`);
  const header = [CODEC_VERSION, fill.length > 0 ? FLAG_EXACT_TEXT : 0, languageCheck(language.language), body.length, fill.length];
  const headerBlock = rsEncode(header, HEADER_PARITY);
  const crc = crc16([...header, ...body, ...fill]);
  const message = [...body, ...fill, (crc >> 8) & 0xff, crc & 0xff];
  const payload: number[] = [];
  const regionOfPayload: Region[] = [];
  const messageIndexOfPayload: (number | null)[] = [];
  let offset = 0;
  for (const { data, parity } of blockLayout(message.length)) {
    const chunk = message.slice(offset, offset + data);
    const block = rsEncode(chunk, parity);
    block.forEach((b, i) => {
      payload.push(b);
      if (i < data) {
        const m = offset + i;
        messageIndexOfPayload.push(m);
        regionOfPayload.push(m < body.length ? "body" : m < body.length + fill.length ? "fill" : "check");
      } else {
        messageIndexOfPayload.push(null);
        regionOfPayload.push("check");
      }
    });
    offset += data;
  }
  const dataStrokes: DataStroke[] = CALL.map((stroke, i) => ({ stroke, region: "call", byteIndex: i, tokenIndex: null }));
  headerBlock.forEach((b, i) => {
    for (const s of nibbles(b)) dataStrokes.push({ stroke: s, region: "header", byteIndex: i, tokenIndex: null });
  });
  payload.forEach((b, i) => {
    const region = regionOfPayload[i] ?? "check";
    const m = messageIndexOfPayload[i] ?? null;
    const tokenIndex = region === "body" && m !== null ? (tokenOfByte[m] ?? null) : null;
    const strokes: (number | null)[] = region === "body" && b === SPACE ? [null, null] : nibbles(b);
    for (const s of strokes) dataStrokes.push({ stroke: s, region, byteIndex: i, tokenIndex });
  });
  return { language, tokens, body, fill, headerBlock, payload, dataStrokes, slots: schedule(language, dataStrokes) };
}

export interface SlotObservation {
  kind: "clave" | "stroke" | "rest";
  stroke?: number;
  confidence?: number;
}

export interface LanguageCandidate {
  language: TimelineEntry;
  score: number;
  callMatches: number;
}

export interface DecodeSuccess {
  ok: true;
  language: TimelineEntry;
  ipa: string;
  text: string | null;
  corrected: number;
  erasures: number;
  callMatches: number;
  candidates: LanguageCandidate[];
}

export interface DecodeFailure {
  ok: false;
  stage: "timeline" | "call" | "header" | "language" | "payload" | "checksum";
  message: string;
  language: TimelineEntry | null;
  callMatches: number;
  candidates: LanguageCandidate[];
}

export type DecodeResult = DecodeSuccess | DecodeFailure;

type DataObservation = number | null | undefined;

function dataObservations(obs: readonly SlotObservation[], entry: TimelineEntry): DataObservation[] {
  const out: DataObservation[] = [];
  for (let i = entry.pulses; i < obs.length; i++) {
    if (isClavePulse(entry, i % entry.pulses)) continue;
    const o = obs[i];
    if (!o) out.push(undefined);
    else if (o.kind === "stroke") out.push(o.stroke);
    else if (o.kind === "rest") out.push(null);
    else out.push(undefined);
  }
  return out;
}

function rankLanguages(obs: readonly SlotObservation[]): LanguageCandidate[] {
  return timelines()
    .map((language) => {
      let agree = 0;
      for (let i = 0; i < obs.length; i++) {
        const expected = isClavePulse(language, i % language.pulses);
        const observed = obs[i]?.kind === "clave";
        agree += expected === observed ? 1 : -1;
      }
      const data = dataObservations(obs, language);
      const callMatches = CALL.reduce((n, s, i) => n + (data[i] === s ? 1 : 0), 0);
      const score = agree / Math.max(1, obs.length) + callMatches / CALL.length;
      return { language, score, callMatches };
    })
    .sort((a, b) => b.score - a.score);
}

function pairToByte(a: DataObservation, b: DataObservation, allowRest: boolean): number | null {
  if (allowRest && a === null && b === null) return SPACE;
  if (typeof a !== "number" || typeof b !== "number") return null;
  return ((a & 0x0f) << 4) | (b & 0x0f);
}

export function decodeObservations(obs: readonly SlotObservation[]): DecodeResult {
  const candidates = rankLanguages(obs);
  const best = candidates[0];
  const fail = (stage: DecodeFailure["stage"], message: string, language: TimelineEntry | null, callMatches = 0): DecodeFailure => ({
    ok: false,
    stage,
    message,
    language,
    callMatches,
    candidates: candidates.slice(0, 3),
  });
  if (!best) return fail("timeline", "No timeline matched the recording.", null);
  const language = best.language;
  if (best.callMatches < MIN_CALL_MATCHES) {
    return fail("call", `Only ${best.callMatches} of ${CALL.length} call strokes were recognised, so the phrase start could not be confirmed.`, language, best.callMatches);
  }
  const data = dataObservations(obs, language);
  let cursor = CALL.length;
  const readBytes = (count: number, allowRest: (i: number) => boolean): { bytes: number[]; erasures: number[] } => {
    const bytes: number[] = [];
    const erasures: number[] = [];
    for (let i = 0; i < count; i++) {
      const b = pairToByte(data[cursor], data[cursor + 1], allowRest(i));
      cursor += 2;
      if (b === null) {
        erasures.push(i);
        bytes.push(0);
      } else bytes.push(b);
    }
    return { bytes, erasures };
  };
  const headerRead = readBytes(HEADER_LENGTH + HEADER_PARITY, () => false);
  let header: number[];
  let corrected = 0;
  let erasureCount = headerRead.erasures.length;
  try {
    const decoded = rsDecode(headerRead.bytes, HEADER_PARITY, headerRead.erasures);
    header = decoded.message;
    corrected += decoded.corrected;
  } catch (error) {
    const reason = error instanceof ReedSolomonError ? error.message : String(error);
    return fail("header", `The header could not be recovered (${reason}).`, language, best.callMatches);
  }
  const [version = 0, flags = 0, langCheck = 0, bodyLength = 0, fillLength = 0] = header;
  if (version !== CODEC_VERSION) return fail("header", `The phrase uses codec version ${version}; this app reads version ${CODEC_VERSION}.`, language, best.callMatches);
  if (langCheck !== languageCheck(language.language)) {
    return fail("language", `The rhythm matched ${language.name}, but the header's language check disagrees, so the language is uncertain.`, language, best.callMatches);
  }
  const messageLength = bodyLength + fillLength + 2;
  const message: number[] = [];
  for (const { data: dataLength, parity } of blockLayout(messageLength)) {
    const start = message.length;
    const read = readBytes(dataLength + parity, (i) => i < dataLength && start + i < bodyLength);
    erasureCount += read.erasures.length;
    try {
      const decoded = rsDecode(read.bytes, parity, read.erasures);
      message.push(...decoded.message);
      corrected += decoded.corrected;
    } catch (error) {
      const reason = error instanceof ReedSolomonError ? error.message : String(error);
      return fail("payload", `Part of the phrase could not be recovered (${reason}).`, language, best.callMatches);
    }
  }
  const body = message.slice(0, bodyLength);
  const fill = message.slice(bodyLength, bodyLength + fillLength);
  const crc = ((message[messageLength - 2] ?? 0) << 8) | (message[messageLength - 1] ?? 0);
  if (crc !== crc16([...header.slice(0, HEADER_LENGTH), ...body, ...fill])) {
    return fail("checksum", "The checksum failed, so the decoded phrase is not trustworthy.", language, best.callMatches);
  }
  let text: string | null = null;
  if ((flags & FLAG_EXACT_TEXT) !== 0) {
    try {
      text = new TextDecoder("utf-8", { fatal: true }).decode(new Uint8Array(fill));
    } catch {
      return fail("checksum", "The exact-text section is not valid UTF-8.", language, best.callMatches);
    }
  }
  return {
    ok: true,
    language,
    ipa: bytesToIpa(body),
    text,
    corrected,
    erasures: erasureCount,
    callMatches: best.callMatches,
    candidates: candidates.slice(0, 3),
  };
}

export function observationsFromSlots(slots: readonly Slot[]): SlotObservation[] {
  return slots.map((slot) => {
    if (slot.kind === "clave") return { kind: "clave" };
    if (slot.data?.stroke === undefined || slot.data.stroke === null) return { kind: "rest" };
    return { kind: "stroke", stroke: slot.data.stroke };
  });
}

export function phraseSummary(phrase: EncodedPhrase): { slots: number; dataSlots: number; strokes: number; bytes: number } {
  const dataSlots = phrase.slots.filter((s) => s.kind === "data").length;
  const strokes = phrase.dataStrokes.filter((d) => d.stroke !== null).length;
  return { slots: phrase.slots.length, dataSlots, strokes, bytes: phrase.headerBlock.length + phrase.payload.length };
}
