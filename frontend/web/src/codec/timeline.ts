import codebook from "@specs/timelines/codebook.v0.json";

export interface TimelineEntry {
  language: string;
  name: string;
  family: string;
  pulses: number;
  pattern: string;
  onsets: readonly number[];
  kind: string;
  origin?: string;
  note?: string;
}

export const CODEBOOK_VERSION: string = codebook.version;
export const NEUTRAL_LANGUAGE = "und";

const ENTRIES: readonly TimelineEntry[] = codebook.entries.map((e) => {
  const entry: TimelineEntry = {
    language: e.language,
    name: e.name,
    family: e.family,
    pulses: e.pulses,
    pattern: e.pattern,
    onsets: e.onsets,
    kind: e.kind,
  };
  if ("origin" in e && typeof e.origin === "string") entry.origin = e.origin;
  if ("note" in e && typeof e.note === "string") entry.note = e.note;
  if (!entry.onsets.includes(0)) throw new Error(`timeline ${entry.language} has no onset on pulse 0`);
  return entry;
});

const BY_LANGUAGE = new Map(ENTRIES.map((e) => [e.language, e]));

export function timelines(): readonly TimelineEntry[] {
  return ENTRIES;
}

export function timelineFor(language: string): TimelineEntry {
  const entry = BY_LANGUAGE.get(language);
  if (!entry) throw new Error(`no timeline for language ${language}`);
  return entry;
}

export function isClavePulse(entry: TimelineEntry, pulseInCycle: number): boolean {
  return entry.onsets.includes(pulseInCycle);
}
