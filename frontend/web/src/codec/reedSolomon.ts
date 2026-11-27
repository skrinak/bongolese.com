const PRIMITIVE = 0x11d;
const EXP = new Uint8Array(512);
const LOG = new Uint8Array(256);

{
  let x = 1;
  for (let i = 0; i < 255; i++) {
    EXP[i] = x;
    LOG[x] = i;
    x <<= 1;
    if (x & 0x100) x ^= PRIMITIVE;
  }
  for (let i = 255; i < 512; i++) EXP[i] = EXP[i - 255] ?? 0;
}

export class ReedSolomonError extends Error {}

function at(values: ArrayLike<number>, index: number): number {
  return values[index] ?? 0;
}

function mul(a: number, b: number): number {
  if (a === 0 || b === 0) return 0;
  return at(EXP, at(LOG, a) + at(LOG, b));
}

function div(a: number, b: number): number {
  if (b === 0) throw new ReedSolomonError("division by zero");
  if (a === 0) return 0;
  return at(EXP, (at(LOG, a) + 255 - at(LOG, b)) % 255);
}

function pow(x: number, power: number): number {
  return at(EXP, (((at(LOG, x) * power) % 255) + 255) % 255);
}

function inverse(x: number): number {
  return at(EXP, 255 - at(LOG, x));
}

function polyScale(p: number[], x: number): number[] {
  return p.map((c) => mul(c, x));
}

function polyAdd(p: number[], q: number[]): number[] {
  const r = new Array<number>(Math.max(p.length, q.length)).fill(0);
  p.forEach((c, i) => (r[i + r.length - p.length] = c));
  q.forEach((c, i) => {
    const k = i + r.length - q.length;
    r[k] = at(r, k) ^ c;
  });
  return r;
}

function polyMul(p: number[], q: number[]): number[] {
  const r = new Array<number>(p.length + q.length - 1).fill(0);
  q.forEach((qc, j) => {
    p.forEach((pc, i) => {
      r[i + j] = at(r, i + j) ^ mul(pc, qc);
    });
  });
  return r;
}

function polyEval(p: number[], x: number): number {
  let y = at(p, 0);
  for (let i = 1; i < p.length; i++) y = mul(y, x) ^ at(p, i);
  return y;
}

function polyDivRemainder(dividend: number[], divisor: number[]): number[] {
  const out = [...dividend];
  for (let i = 0; i < dividend.length - (divisor.length - 1); i++) {
    const coef = at(out, i);
    if (coef === 0) continue;
    for (let j = 1; j < divisor.length; j++) {
      const d = at(divisor, j);
      if (d !== 0) out[i + j] = at(out, i + j) ^ mul(d, coef);
    }
  }
  return out.slice(out.length - (divisor.length - 1));
}

const generators = new Map<number, number[]>();

function generator(nsym: number): number[] {
  const cached = generators.get(nsym);
  if (cached) return cached;
  let g = [1];
  for (let i = 0; i < nsym; i++) g = polyMul(g, [1, pow(2, i)]);
  generators.set(nsym, g);
  return g;
}

export function rsEncode(message: readonly number[], nsym: number): number[] {
  if (message.length + nsym > 255) throw new ReedSolomonError("block longer than 255 bytes");
  const gen = generator(nsym);
  const out = [...message, ...new Array<number>(nsym).fill(0)];
  for (let i = 0; i < message.length; i++) {
    const coef = at(out, i);
    if (coef === 0) continue;
    for (let j = 1; j < gen.length; j++) out[i + j] = at(out, i + j) ^ mul(at(gen, j), coef);
  }
  return [...message, ...out.slice(message.length)];
}

function syndromes(block: number[], nsym: number): number[] {
  const s = [0];
  for (let i = 0; i < nsym; i++) s.push(polyEval(block, pow(2, i)));
  return s;
}

function errataLocator(coefPositions: number[]): number[] {
  let loc = [1];
  for (const p of coefPositions) loc = polyMul(loc, polyAdd([1], [pow(2, p), 0]));
  return loc;
}

function errorEvaluator(synd: number[], errLoc: number[], nsym: number): number[] {
  const divisor = [1, ...new Array<number>(nsym + 1).fill(0)];
  return polyDivRemainder(polyMul(synd, errLoc), divisor);
}

function correctErrata(block: number[], synd: number[], errPos: number[]): number[] {
  const coefPos = errPos.map((p) => block.length - 1 - p);
  const errLoc = errataLocator(coefPos);
  const errEval = errorEvaluator([...synd].reverse(), errLoc, errLoc.length - 1).reverse();
  const xs = coefPos.map((c) => pow(2, -(255 - c)));
  const magnitudes = new Array<number>(block.length).fill(0);
  xs.forEach((xi, i) => {
    const xiInv = inverse(xi);
    let locPrime = 1;
    xs.forEach((xj, j) => {
      if (j !== i) locPrime = mul(locPrime, 1 ^ mul(xiInv, xj));
    });
    if (locPrime === 0) throw new ReedSolomonError("could not find error magnitude");
    const y = mul(xi, polyEval([...errEval].reverse(), xiInv));
    magnitudes[at(errPos, i)] = div(y, locPrime);
  });
  return polyAdd(block, magnitudes);
}

function errorLocator(synd: number[], nsym: number, eraseCount: number): number[] {
  let errLoc = [1];
  let oldLoc = [1];
  const shift = synd.length > nsym ? synd.length - nsym : 0;
  for (let i = 0; i < nsym - eraseCount; i++) {
    const k = i + shift;
    let delta = at(synd, k);
    for (let j = 1; j < errLoc.length; j++) delta ^= mul(at(errLoc, errLoc.length - 1 - j), at(synd, k - j));
    oldLoc = [...oldLoc, 0];
    if (delta !== 0) {
      if (oldLoc.length > errLoc.length) {
        const next = polyScale(oldLoc, delta);
        oldLoc = polyScale(errLoc, inverse(delta));
        errLoc = next;
      }
      errLoc = polyAdd(errLoc, polyScale(oldLoc, delta));
    }
  }
  while (errLoc.length > 0 && errLoc[0] === 0) errLoc.shift();
  const errs = errLoc.length - 1;
  if (errs * 2 + eraseCount > nsym) throw new ReedSolomonError("too many errors to correct");
  return errLoc;
}

function findErrors(errLoc: number[], length: number): number[] {
  const errs = errLoc.length - 1;
  const positions: number[] = [];
  for (let i = 0; i < length; i++) {
    if (polyEval(errLoc, pow(2, i)) === 0) positions.push(length - 1 - i);
  }
  if (positions.length !== errs) throw new ReedSolomonError("error locator found the wrong number of roots");
  return positions;
}

function forneySyndromes(synd: number[], erasures: number[], length: number): number[] {
  const f = synd.slice(1);
  for (const p of erasures) {
    const x = pow(2, length - 1 - p);
    for (let j = 0; j < f.length - 1; j++) f[j] = mul(at(f, j), x) ^ at(f, j + 1);
  }
  return f;
}

export interface RsDecoded {
  message: number[];
  corrected: number;
}

export function rsDecode(block: readonly number[], nsym: number, erasures: readonly number[] = []): RsDecoded {
  if (block.length > 255) throw new ReedSolomonError("block longer than 255 bytes");
  if (erasures.length > nsym) throw new ReedSolomonError("too many erasures to correct");
  const out = [...block];
  for (const p of erasures) out[p] = 0;
  const synd = syndromes(out, nsym);
  if (synd.every((s) => s === 0)) {
    return { message: out.slice(0, out.length - nsym), corrected: 0 };
  }
  const fsynd = forneySyndromes(synd, [...erasures], out.length);
  const errLoc = errorLocator(fsynd, nsym, erasures.length);
  const errPos = findErrors([...errLoc].reverse(), out.length);
  const fixed = correctErrata(out, synd, [...erasures, ...errPos]);
  if (syndromes(fixed, nsym).some((s) => s !== 0)) throw new ReedSolomonError("could not correct block");
  const changed = fixed.reduce((n, v, i) => n + (v === block[i] ? 0 : 1), 0);
  return { message: fixed.slice(0, fixed.length - nsym), corrected: changed };
}
