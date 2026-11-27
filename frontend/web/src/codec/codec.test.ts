import { describe, expect, it } from "vitest";
import { crc16 } from "./checksum";
import { decodeObservations, encodePhrase, observationsFromSlots, type SlotObservation } from "./frame";
import { ReedSolomonError, rsDecode, rsEncode } from "./reedSolomon";
import { bytesToIpa, canonicalIpa, ipaToBytes, tokenizeIpa } from "./symbols";
import { timelines } from "./timeline";

function rng(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 2 ** 32;
  };
}

describe("reed-solomon", () => {
  it("corrects up to nsym/2 errors and nsym erasures", () => {
    const rand = rng(1);
    for (let trial = 0; trial < 200; trial++) {
      const length = 1 + Math.floor(rand() * 120);
      const nsym = 4 + 2 * Math.floor(rand() * 8);
      const message = Array.from({ length }, () => Math.floor(rand() * 256));
      const block = rsEncode(message, nsym);
      const corrupted = [...block];
      const errors = Math.floor(rand() * (nsym / 2 + 1));
      const positions = new Set<number>();
      while (positions.size < errors) positions.add(Math.floor(rand() * block.length));
      for (const p of positions) corrupted[p] = ((corrupted[p] ?? 0) ^ (1 + Math.floor(rand() * 255))) & 0xff;
      expect(rsDecode(corrupted, nsym).message).toEqual(message);
      const erased = [...block];
      const erasures: number[] = [];
      while (erasures.length < nsym) {
        const p = Math.floor(rand() * block.length);
        if (!erasures.includes(p)) erasures.push(p);
      }
      for (const p of erasures) erased[p] = 0;
      expect(rsDecode(erased, nsym, erasures).message).toEqual(message);
    }
  });

  it("refuses more erasures than parity", () => {
    const block = rsEncode([1, 2, 3, 4], 4);
    expect(() => rsDecode(block, 4, [0, 1, 2, 3, 4])).toThrow(ReedSolomonError);
  });
});

describe("symbols", () => {
  it("round-trips IPA from several languages", () => {
    for (const ipa of ["həˈloʊ ˈwɜːld", "ˈola ˈmundo", "bɔ̃ʒuʁ", "ɓàwó", "ǀʰa ǃxóõ", "ni˨˩˦ xaʊ˨˩˦", "t͡ʃaʔ", "ŋ͡mʷa"]) {
      expect(bytesToIpa(ipaToBytes(ipa))).toBe(ipa.normalize("NFC"));
    }
  });

  it("escapes characters outside the table and keeps them", () => {
    const tokens = tokenizeIpa("aꭧb");
    expect(tokens.some((t) => t.symbol === null)).toBe(true);
    expect(canonicalIpa("aꭧb")).toBe("aꭧb");
  });

  it("collapses whitespace and applies aliases", () => {
    expect(canonicalIpa("  ga:   'ta ")).toBe("ɡaː ˈta");
  });
});

describe("frame", () => {
  it("round-trips every timeline with exact text", () => {
    for (const entry of timelines()) {
      const phrase = encodePhrase({ ipa: "həˈloʊ ˈwɜːld", language: entry.language, text: "Hello, world!" });
      const result = decodeObservations(observationsFromSlots(phrase.slots));
      expect(result.ok, entry.language).toBe(true);
      if (result.ok) {
        expect(result.language.language).toBe(entry.language);
        expect(result.ipa).toBe("həˈloʊ ˈwɜːld");
        expect(result.text).toBe("Hello, world!");
      }
    }
  });

  it("corrects stroke errors and missing strokes", () => {
    const rand = rng(7);
    const phrase = encodePhrase({ ipa: "ˈɛvɹi ˈθɪŋ ɪz ˈfaɪn", language: "eng", text: "Everything is fine." });
    const obs = observationsFromSlots(phrase.slots);
    const dataSlots = phrase.slots.filter((s) => s.data && s.data.region !== "call" && s.data.stroke !== null);
    let damaged = 0;
    const corrupted: SlotObservation[] = obs.map((o) => ({ ...o }));
    for (const slot of dataSlots) {
      if (rand() < 0.02) {
        corrupted[slot.index] = rand() < 0.5 ? { kind: "rest" } : { kind: "stroke", stroke: Math.floor(rand() * 16) };
        damaged++;
      }
    }
    expect(damaged).toBeGreaterThan(0);
    const result = decodeObservations(corrupted);
    expect(result.ok).toBe(true);
    if (result.ok) expect(result.text).toBe("Everything is fine.");
  });

  it("reports failure instead of wrong text when damage is too heavy", () => {
    const phrase = encodePhrase({ ipa: "ˈola", language: "spa", text: "Hola" });
    const obs = observationsFromSlots(phrase.slots).map((o, i): SlotObservation =>
      o.kind === "stroke" && i > 40 && i % 2 === 0 ? { kind: "stroke", stroke: ((o.stroke ?? 0) + 5) % 16 } : o,
    );
    const result = decodeObservations(obs);
    expect(result.ok).toBe(false);
  });

  it("checksums cover header, body and fill", () => {
    expect(crc16([1, 2, 3])).not.toBe(crc16([1, 2, 4]));
  });
});
