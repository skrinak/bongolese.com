import table from "@specs/codec/symbols.v0.json";

export interface SymbolInfo {
  byte: number;
  ipa: string;
  name: string;
  group: string;
}

export interface IpaToken {
  text: string;
  bytes: number[];
  symbol: SymbolInfo | null;
}

export const SYMBOL_TABLE_VERSION: string = table.version;
export const ESCAPE: number = table.escape;
export const SPACE: number = table.space;

const SYMBOLS: readonly SymbolInfo[] = table.symbols;
const BY_BYTE = new Map<number, SymbolInfo>(SYMBOLS.map((s) => [s.byte, s]));
const BY_IPA = new Map<string, SymbolInfo>(SYMBOLS.map((s) => [s.ipa, s]));
const ALIASES = new Map<string, string>(Object.entries(table.aliases));

export function allSymbols(): readonly SymbolInfo[] {
  return SYMBOLS;
}

export function symbolForByte(byte: number): SymbolInfo | undefined {
  return BY_BYTE.get(byte);
}

function escapeBytes(codePoint: number): number[] {
  return [ESCAPE, (codePoint >> 16) & 0xff, (codePoint >> 8) & 0xff, codePoint & 0xff];
}

function tokensForChar(ch: string): IpaToken[] {
  const direct = BY_IPA.get(ch);
  if (direct) return [{ text: ch, bytes: [direct.byte], symbol: direct }];
  const decomposed = ch.normalize("NFD");
  if (decomposed !== ch) {
    const parts = Array.from(decomposed);
    if (parts.every((p) => BY_IPA.has(p))) return parts.flatMap(tokensForChar);
  }
  const codePoint = ch.codePointAt(0) ?? 0;
  return [{ text: ch, bytes: escapeBytes(codePoint), symbol: null }];
}

export function tokenizeIpa(ipa: string): IpaToken[] {
  const tokens: IpaToken[] = [];
  const pending = Array.from(ipa.normalize("NFC").trim());
  while (pending.length > 0) {
    const ch = pending.shift() ?? "";
    if (/\s/u.test(ch)) {
      const last = tokens.at(-1);
      if (last && last.bytes[0] !== SPACE) tokens.push({ text: " ", bytes: [SPACE], symbol: BY_BYTE.get(SPACE) ?? null });
      continue;
    }
    const alias = ALIASES.get(ch);
    if (alias !== undefined) {
      pending.unshift(...Array.from(alias));
      continue;
    }
    tokens.push(...tokensForChar(ch));
  }
  while (tokens.at(-1)?.bytes[0] === SPACE) tokens.pop();
  return tokens;
}

export function ipaToBytes(ipa: string): number[] {
  return tokenizeIpa(ipa).flatMap((t) => t.bytes);
}

export function bytesToIpa(bytes: readonly number[]): string {
  let out = "";
  for (let i = 0; i < bytes.length; i++) {
    const b = bytes[i] ?? 0;
    if (b === ESCAPE) {
      const cp = ((bytes[i + 1] ?? 0) << 16) | ((bytes[i + 2] ?? 0) << 8) | (bytes[i + 3] ?? 0);
      out += cp > 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : "�";
      i += 3;
      continue;
    }
    out += BY_BYTE.get(b)?.ipa ?? "�";
  }
  return out.normalize("NFC");
}

export function canonicalIpa(ipa: string): string {
  return bytesToIpa(ipaToBytes(ipa));
}
