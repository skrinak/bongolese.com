export const FFT_SIZE = 1024;
export const HOP = 256;
export const MEL_BANDS = 40;
const MEL_LOW = 80;
const MEL_HIGH = 16000;

const hann = new Float32Array(FFT_SIZE).map((_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / FFT_SIZE));
const bitReverse = new Uint16Array(FFT_SIZE);
{
  const bits = Math.log2(FFT_SIZE);
  for (let i = 0; i < FFT_SIZE; i++) {
    let r = 0;
    for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
    bitReverse[i] = r;
  }
}

const TWIDDLE_RE = new Float32Array(FFT_SIZE / 2);
const TWIDDLE_IM = new Float32Array(FFT_SIZE / 2);
for (let k = 0; k < FFT_SIZE / 2; k++) {
  TWIDDLE_RE[k] = Math.cos((-2 * Math.PI * k) / FFT_SIZE);
  TWIDDLE_IM[k] = Math.sin((-2 * Math.PI * k) / FFT_SIZE);
}

function fftInPlace(re: Float32Array, im: Float32Array): void {
  for (let i = 0; i < FFT_SIZE; i++) {
    const j = bitReverse[i] ?? 0;
    if (j > i) {
      const tr = re[i] ?? 0;
      re[i] = re[j] ?? 0;
      re[j] = tr;
      const ti = im[i] ?? 0;
      im[i] = im[j] ?? 0;
      im[j] = ti;
    }
  }
  for (let size = 2; size <= FFT_SIZE; size *= 2) {
    const half = size / 2;
    const stride = FFT_SIZE / size;
    for (let start = 0; start < FFT_SIZE; start += size) {
      for (let k = 0; k < half; k++) {
        const wr = TWIDDLE_RE[k * stride] ?? 0;
        const wi = TWIDDLE_IM[k * stride] ?? 0;
        const a = start + k;
        const b = a + half;
        const br = re[b] ?? 0;
        const bi = im[b] ?? 0;
        const tr = wr * br - wi * bi;
        const ti = wr * bi + wi * br;
        const ar = re[a] ?? 0;
        const ai = im[a] ?? 0;
        re[b] = ar - tr;
        im[b] = ai - ti;
        re[a] = ar + tr;
        im[a] = ai + ti;
      }
    }
  }
}

interface Band {
  first: number;
  weights: Float32Array;
}

const filterbanks = new Map<number, Band[]>();

function melOf(hz: number): number {
  return 2595 * Math.log10(1 + hz / 700);
}

function hzOf(mel: number): number {
  return 700 * (10 ** (mel / 2595) - 1);
}

function filterbank(sampleRate: number): Band[] {
  const cached = filterbanks.get(sampleRate);
  if (cached) return cached;
  const bins = FFT_SIZE / 2 + 1;
  const high = Math.min(MEL_HIGH, sampleRate / 2);
  const points = Array.from({ length: MEL_BANDS + 2 }, (_, i) => hzOf(melOf(MEL_LOW) + ((melOf(high) - melOf(MEL_LOW)) * i) / (MEL_BANDS + 1)));
  const bank = Array.from({ length: MEL_BANDS }, (_, m): Band => {
    const lo = points[m] ?? 0;
    const mid = points[m + 1] ?? 0;
    const hi = points[m + 2] ?? 0;
    const weights: number[] = [];
    let first = -1;
    for (let k = 0; k < bins; k++) {
      const hz = (k * sampleRate) / FFT_SIZE;
      if (hz > lo && hz < hi) {
        if (first < 0) first = k;
        weights.push(hz <= mid ? (hz - lo) / (mid - lo) : (hi - hz) / (hi - mid));
      }
    }
    return { first: Math.max(0, first), weights: Float32Array.from(weights) };
  });
  filterbanks.set(sampleRate, bank);
  return bank;
}

const scratchRe = new Float32Array(FFT_SIZE);
const scratchIm = new Float32Array(FFT_SIZE);
const scratchPower = new Float32Array(FFT_SIZE / 2 + 1);

export function logMelFrame(samples: Float32Array, start: number, sampleRate: number, out: Float32Array, outOffset = 0): void {
  melPowerFrame(samples, start, sampleRate, out, outOffset);
  for (let m = 0; m < MEL_BANDS; m++) out[outOffset + m] = 10 * Math.log10((out[outOffset + m] ?? 0) + 1e-10);
}

export function melPowerFrame(samples: Float32Array, start: number, sampleRate: number, out: Float32Array, outOffset = 0): void {
  const re = scratchRe;
  const im = scratchIm;
  for (let i = 0; i < FFT_SIZE; i++) {
    const s = start + i;
    re[i] = s >= 0 && s < samples.length ? (samples[s] ?? 0) * (hann[i] ?? 0) : 0;
    im[i] = 0;
  }
  fftInPlace(re, im);
  for (let k = 0; k <= FFT_SIZE / 2; k++) scratchPower[k] = (re[k] ?? 0) ** 2 + (im[k] ?? 0) ** 2;
  const bank = filterbank(sampleRate);
  for (let m = 0; m < MEL_BANDS; m++) {
    const band = bank[m];
    let e = 0;
    if (band) for (let j = 0; j < band.weights.length; j++) e += (band.weights[j] ?? 0) * (scratchPower[band.first + j] ?? 0);
    out[outOffset + m] = e;
  }
}

export function logMelSpectrogram(samples: Float32Array, sampleRate: number): { frames: Float32Array[]; hop: number } {
  const count = Math.max(0, Math.floor((samples.length - FFT_SIZE) / HOP) + 1);
  const frames: Float32Array[] = [];
  for (let t = 0; t < count; t++) {
    const frame = new Float32Array(MEL_BANDS);
    logMelFrame(samples, t * HOP, sampleRate, frame);
    frames.push(frame);
  }
  return { frames, hop: HOP };
}
