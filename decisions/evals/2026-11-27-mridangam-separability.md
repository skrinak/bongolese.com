# Scorecard — mridangam stroke separability (simulated channel)

> **Generated artifact** — produced by `uv run --project utils/strokelab python -m strokelab.mridangam` on 2026-11-27. Written once, never
> hand-edited; re-running writes a new dated file.

> **Research only.** The audio is the CompMusic Mridangam Stroke Dataset (Zenodo record 1265188,
> Freesound pack 14159 by akshaylaya), licensed **CC BY-NC**. It was used to measure separability and
> was not copied out of `scratch/`; none of it can ship in the app.

Run time 11.3 min · seed 20261127 · full run · 7143 usable recordings (19 rejected) · at most 60 recordings per class · renders per class per fold: 150 train, 100 test per condition.

## Method

- The S2 method from `decisions/evals/2026-11-27-stroke-separability.md`: preceding stroke 125 ms earlier in 85% of examples, the same simulated speaker, room, noise and codec channel, 40-band log-mel windows of 50 and 100 ms, logistic regression.
- Two folds split by recording: every test sound comes from a recording the model never trained on.
- Preceding strokes are drawn from the same framing's pool, so masking between mridangam strokes is part of the measurement.
- Classes with fewer than 10 recordings are excluded; recordings shorter than 80 ms are rejected.
- "Level 125 ms after peak" is the median envelope level relative to the peak; above -12 dB the stroke masks the next one. Where the recording is cut before 125 ms, its level at the cut is used instead, so the value understates the real sustain.

## Recordings

| Stroke | B | C | C# | D | D# | E | Total |
|---|---|---|---|---|---|---|---|
| `bheem` | 5 | 3 | 1 | 0 | 15 | 25 | 49 |
| `cha` | 57 | 50 | 54 | 67 | 49 | 53 | 330 |
| `dheem` | 127 | 86 | 75 | 12 | 110 | 54 | 464 |
| `dhin` | 48 | 48 | 63 | 12 | 198 | 113 | 482 |
| `num` | 81 | 98 | 97 | 18 | 143 | 60 | 497 |
| `ta` | 145 | 165 | 217 | 180 | 119 | 105 | 931 |
| `tha` | 200 | 185 | 210 | 224 | 196 | 160 | 1175 |
| `tham` | 87 | 77 | 33 | 27 | 92 | 50 | 366 |
| `thi` | 435 | 334 | 369 | 283 | 442 | 345 | 2208 |
| `thom` | 136 | 80 | 72 | 90 | 128 | 135 | 641 |

Rejected recordings: 19 × shorter than 80 ms.

## 1. Strokes as classes, tonics pooled

### Pooled tonics

Candidates (10): `mridangam:bheem`, `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`, `mridangam:thi`, `mridangam:thom`.

Model chosen at `air20`: `logreg@100`. Run time 1.4 min.

| Condition | logreg@50 | logreg@100 |
|---|---|---|
| digital | 84.5% | 86.6% |
| air30 | 75.2% | 76.8% |
| air20 | 75.2% | 76.7% |
| air10 | 69.5% | 69.0% |
| air20-codec | 72.6% | 74.4% |
| air20-hp300 | 73.9% | 74.1% |
| air20-hp800 | 75.2% | 75.1% |

Full set worst pairwise confusion at `air20`: 27.0%. Worst pairs (true → heard):

- `mridangam:tham` → `mridangam:thom`: 27.0%
- `mridangam:thom` → `mridangam:tham`: 19.0%
- `mridangam:thi` → `mridangam:ta`: 17.5%
- `mridangam:dheem` → `mridangam:thom`: 12.5%
- `mridangam:ta` → `mridangam:thi`: 11.5%
- `mridangam:tha` → `mridangam:thom`: 9.5%

**Largest set with every pairwise confusion under 1% at `air20`: 2 strokes** — `mridangam:dheem`, `mridangam:num`.

Best 8: `mridangam:bheem`, `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`.

| Condition | Held-out takes | Worst pair, held-out | Seen takes |
|---|---|---|---|
| digital | 91.8% | 12.5% | 96.1% |
| air30 | 84.1% | 18.0% | 90.9% |
| air20 | 84.4% | 23.0% | 90.2% |
| air10 | 77.4% | 22.5% | 83.7% |
| air20-codec | 82.3% | 22.0% | 86.9% |
| air20-hp300 | 85.7% | 27.5% | 90.4% |
| air20-hp800 | 80.9% | 24.0% | 89.8% |

Per-stroke accuracy, full set, held-out takes:

| Stroke | Files | Below 300 Hz | Below 500 Hz | Level 125 ms after peak | Files cut before 125 ms | air20 | air10 | air20-hp300 | air20-hp800 |
|---|---|---|---|---|---|---|---|---|---|
| `mridangam:bheem` | 49 | 0.97 | 0.99 | -5.5 dB (masks) | 12.5% | 88.0% | 86.0% | 92.5% | 80.5% |
| `mridangam:cha` | 330 | 0.19 | 0.68 | -21.1 dB (clear) | 12.5% | 90.0% | 83.5% | 86.5% | 96.5% |
| `mridangam:dheem` | 464 | 0.63 | 0.97 | -20.2 dB (clear) | 0.0% | 67.5% | 45.0% | 57.5% | 60.0% |
| `mridangam:dhin` | 482 | 0.24 | 0.82 | -23.9 dB (clear) | 22.5% | 83.5% | 79.5% | 82.0% | 88.0% |
| `mridangam:num` | 497 | 0.04 | 0.19 | -35.9 dB (clear) | 15.0% | 86.0% | 83.0% | 74.5% | 88.5% |
| `mridangam:ta` | 931 | 0.30 | 0.76 | -30.3 dB (clear) | 12.5% | 83.0% | 69.5% | 85.0% | 81.5% |
| `mridangam:tha` | 1175 | 0.45 | 0.91 | -38.2 dB (clear) | 2.5% | 83.5% | 88.0% | 86.0% | 84.0% |
| `mridangam:tham` | 366 | 0.66 | 0.95 | -19.4 dB (clear) | 2.5% | 51.5% | 42.0% | 45.0% | 45.0% |
| `mridangam:thi` | 2208 | 0.21 | 0.72 | -32.1 dB (clear) | 27.5% | 73.0% | 60.0% | 70.5% | 68.0% |
| `mridangam:thom` | 641 | 0.69 | 0.97 | -19.1 dB (clear) | 0.0% | 61.0% | 54.0% | 61.5% | 59.0% |

## 1b. Strokes as classes, one tonic at a time

| Tonic | Largest under 1% | Members | Full-set accuracy air20 | Full-set worst pair |
|---|---|---|---|---|
| B | 0 |  | 75.1% | 23.0% |
| C | 3 | `mridangam:dheem`, `mridangam:num`, `mridangam:ta` | 78.8% | 19.5% |
| C# | 0 |  | 77.2% | 25.0% |
| D | 2 | `mridangam:dheem`, `mridangam:num` | 76.0% | 26.0% |
| D# | 0 |  | 75.0% | 26.5% |
| E | 2 | `mridangam:num`, `mridangam:thom` | 74.4% | 30.0% |

Best tonic: **C**.

### Best tonic (C), full evaluation

Candidates (9): `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`, `mridangam:thi`, `mridangam:thom`.

Model chosen at `air20`: `logreg@100`. Run time 1.2 min.

| Condition | logreg@50 | logreg@100 |
|---|---|---|
| digital | 85.5% | 87.1% |
| air30 | 77.9% | 80.9% |
| air20 | 76.4% | 78.8% |
| air10 | 71.8% | 73.4% |
| air20-codec | 73.2% | 76.2% |
| air20-hp300 | 74.6% | 77.2% |
| air20-hp800 | 77.3% | 79.3% |

Full set worst pairwise confusion at `air20`: 19.5%. Worst pairs (true → heard):

- `mridangam:tham` → `mridangam:thom`: 19.5%
- `mridangam:thom` → `mridangam:tham`: 13.5%
- `mridangam:thom` → `mridangam:dheem`: 12.5%
- `mridangam:thi` → `mridangam:ta`: 12.5%
- `mridangam:cha` → `mridangam:dhin`: 11.5%
- `mridangam:dheem` → `mridangam:thom`: 11.5%

**Largest set with every pairwise confusion under 1% at `air20`: 3 strokes** — `mridangam:dheem`, `mridangam:num`, `mridangam:ta`.

Best 8: `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`, `mridangam:thi`.

| Condition | Held-out takes | Worst pair, held-out | Seen takes |
|---|---|---|---|
| digital | 89.0% | 13.5% | 93.9% |
| air30 | 83.3% | 16.0% | 87.9% |
| air20 | 82.4% | 19.0% | 88.8% |
| air10 | 77.9% | 20.0% | 82.1% |
| air20-codec | 81.4% | 18.0% | 85.5% |
| air20-hp300 | 82.7% | 23.0% | 87.5% |
| air20-hp800 | 82.8% | 13.0% | 87.7% |

Per-stroke accuracy, full set, held-out takes:

| Stroke | Files | Below 300 Hz | Below 500 Hz | Level 125 ms after peak | Files cut before 125 ms | air20 | air10 | air20-hp300 | air20-hp800 |
|---|---|---|---|---|---|---|---|---|---|
| `mridangam:cha` | 50 | 0.28 | 0.55 | -19.6 dB (clear) | 37.5% | 85.5% | 85.5% | 86.0% | 92.0% |
| `mridangam:dheem` | 86 | 0.56 | 0.97 | -18.1 dB (clear) | 0.0% | 78.0% | 57.0% | 79.5% | 72.5% |
| `mridangam:dhin` | 48 | 0.45 | 0.65 | -19.7 dB (clear) | 10.0% | 80.0% | 72.5% | 74.5% | 80.0% |
| `mridangam:num` | 98 | 0.02 | 0.12 | -31.2 dB (clear) | 15.0% | 87.5% | 88.5% | 87.5% | 92.5% |
| `mridangam:ta` | 165 | 0.28 | 0.71 | -31.8 dB (clear) | 12.5% | 88.5% | 78.5% | 84.5% | 89.0% |
| `mridangam:tha` | 185 | 0.35 | 0.92 | -39.1 dB (clear) | 0.0% | 95.5% | 92.5% | 96.0% | 92.0% |
| `mridangam:tham` | 77 | 0.57 | 0.95 | -18.5 dB (clear) | 10.0% | 56.5% | 50.5% | 46.0% | 51.0% |
| `mridangam:thi` | 334 | 0.25 | 0.62 | -33.5 dB (clear) | 30.0% | 71.5% | 66.5% | 68.5% | 71.5% |
| `mridangam:thom` | 80 | 0.61 | 0.97 | -19.4 dB (clear) | 5.0% | 66.0% | 69.5% | 72.5% | 73.0% |

Clave coexistence on `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`, `mridangam:thi` (VCSL claves at 0 dB):

| Mode | Condition | Clave hit rate | False alarms | Perfect cycles | Data accuracy on clave slots |
|---|---|---|---|---|---|
| reserved | digital | 99.8% | 0.0% | 99.0% | n/a |
| reserved | air30 | 99.6% | 0.1% | 97.0% | n/a |
| reserved | air20 | 99.8% | 0.1% | 98.0% | n/a |
| reserved | air10 | 99.0% | 0.0% | 96.0% | n/a |
| reserved | air20-codec | 99.4% | 0.0% | 98.0% | n/a |
| overlay | digital | 97.0% | 0.1% | 85.0% | 76.6% |
| overlay | air30 | 96.2% | 0.3% | 82.0% | 68.0% |
| overlay | air20 | 95.6% | 0.1% | 80.0% | 65.8% |
| overlay | air10 | 93.2% | 0.0% | 73.0% | 63.8% |
| overlay | air20-codec | 94.6% | 0.0% | 77.0% | 62.0% |

## 2. Stroke × tonic as classes

### Stroke × tonic

Candidates (56): `mridangam:bheem@D#`, `mridangam:bheem@E`, `mridangam:cha@B`, `mridangam:cha@C`, `mridangam:cha@C#`, `mridangam:cha@D`, `mridangam:cha@D#`, `mridangam:cha@E`, `mridangam:dheem@B`, `mridangam:dheem@C`, `mridangam:dheem@C#`, `mridangam:dheem@D`, `mridangam:dheem@D#`, `mridangam:dheem@E`, `mridangam:dhin@B`, `mridangam:dhin@C`, `mridangam:dhin@C#`, `mridangam:dhin@D`, `mridangam:dhin@D#`, `mridangam:dhin@E`, `mridangam:num@B`, `mridangam:num@C`, `mridangam:num@C#`, `mridangam:num@D`, `mridangam:num@D#`, `mridangam:num@E`, `mridangam:ta@B`, `mridangam:ta@C`, `mridangam:ta@C#`, `mridangam:ta@D`, `mridangam:ta@D#`, `mridangam:ta@E`, `mridangam:tha@B`, `mridangam:tha@C`, `mridangam:tha@C#`, `mridangam:tha@D`, `mridangam:tha@D#`, `mridangam:tha@E`, `mridangam:tham@B`, `mridangam:tham@C`, `mridangam:tham@C#`, `mridangam:tham@D`, `mridangam:tham@D#`, `mridangam:tham@E`, `mridangam:thi@B`, `mridangam:thi@C`, `mridangam:thi@C#`, `mridangam:thi@D`, `mridangam:thi@D#`, `mridangam:thi@E`, `mridangam:thom@B`, `mridangam:thom@C`, `mridangam:thom@C#`, `mridangam:thom@D`, `mridangam:thom@D#`, `mridangam:thom@E`.

Model chosen at `air20`: `logreg@100`. Run time 2.8 min.

| Condition | logreg@50 | logreg@100 |
|---|---|---|
| digital | 68.2% | 72.9% |
| air30 | 55.0% | 57.3% |
| air20 | 53.0% | 55.7% |
| air10 | 47.9% | 49.4% |
| air20-codec | 50.1% | 52.5% |
| air20-hp300 | 52.3% | 55.2% |
| air20-hp800 | 53.9% | 55.9% |

Full set worst pairwise confusion at `air20`: 32.0%. Worst pairs (true → heard):

- `mridangam:dheem@E` → `mridangam:dhin@E`: 32.0%
- `mridangam:tha@B` → `mridangam:tha@C`: 26.0%
- `mridangam:num@D#` → `mridangam:tham@D#`: 25.5%
- `mridangam:dheem@D#` → `mridangam:dhin@D#`: 25.0%
- `mridangam:dhin@D#` → `mridangam:dheem@D#`: 25.0%
- `mridangam:num@E` → `mridangam:tham@E`: 23.0%

**Largest set with every pairwise confusion under 1% at `air20`: 3 strokes** — `mridangam:num@C`, `mridangam:num@E`, `mridangam:ta@C`.

Best 16: `mridangam:bheem@E`, `mridangam:cha@C`, `mridangam:dheem@D`, `mridangam:dheem@D#`, `mridangam:dhin@B`, `mridangam:dhin@D`, `mridangam:dhin@E`, `mridangam:num@C`, `mridangam:num@D`, `mridangam:num@E`, `mridangam:ta@C`, `mridangam:ta@E`, `mridangam:tha@E`, `mridangam:tham@D#`, `mridangam:thi@D#`, `mridangam:thom@E`.

Best 8: `mridangam:bheem@E`, `mridangam:cha@C`, `mridangam:dheem@B`, `mridangam:dheem@D#`, `mridangam:dhin@D`, `mridangam:num@D`, `mridangam:num@E`, `mridangam:ta@B`.

Per-stroke accuracy, full set, held-out takes:

| Stroke | air20 | air10 | air20-hp300 | air20-hp800 |
|---|---|---|---|---|
| `mridangam:bheem@D#` | 72.0% | 67.5% | 75.5% | 72.0% |
| `mridangam:bheem@E` | 84.0% | 80.5% | 94.0% | 74.0% |
| `mridangam:cha@B` | 82.0% | 75.0% | 77.5% | 89.0% |
| `mridangam:cha@C` | 83.0% | 77.5% | 83.0% | 86.5% |
| `mridangam:cha@C#` | 68.0% | 64.0% | 69.0% | 72.0% |
| `mridangam:cha@D` | 78.0% | 72.5% | 72.5% | 78.5% |
| `mridangam:cha@D#` | 65.5% | 65.0% | 71.5% | 69.5% |
| `mridangam:cha@E` | 57.5% | 51.0% | 69.5% | 53.0% |
| `mridangam:dheem@B` | 47.5% | 36.5% | 41.0% | 51.0% |
| `mridangam:dheem@C` | 50.5% | 29.5% | 44.5% | 51.5% |
| `mridangam:dheem@C#` | 62.0% | 35.0% | 53.0% | 60.5% |
| `mridangam:dheem@D` | 50.5% | 42.0% | 50.0% | 47.0% |
| `mridangam:dheem@D#` | 70.0% | 65.0% | 61.0% | 76.5% |
| `mridangam:dheem@E` | 48.0% | 47.0% | 51.0% | 44.5% |
| `mridangam:dhin@B` | 85.0% | 76.0% | 83.5% | 86.5% |
| `mridangam:dhin@C` | 73.5% | 69.0% | 73.5% | 67.5% |
| `mridangam:dhin@C#` | 75.5% | 70.5% | 72.0% | 82.0% |
| `mridangam:dhin@D` | 85.5% | 80.0% | 86.0% | 79.5% |
| `mridangam:dhin@D#` | 62.0% | 57.5% | 70.0% | 58.0% |
| `mridangam:dhin@E` | 67.0% | 54.5% | 69.0% | 58.0% |
| `mridangam:num@B` | 71.0% | 68.5% | 67.0% | 85.0% |
| `mridangam:num@C` | 82.0% | 75.0% | 75.5% | 81.5% |
| `mridangam:num@C#` | 60.0% | 63.0% | 72.0% | 68.0% |
| `mridangam:num@D` | 75.0% | 77.0% | 70.5% | 79.0% |
| `mridangam:num@D#` | 57.0% | 52.0% | 53.5% | 63.0% |
| `mridangam:num@E` | 61.0% | 62.5% | 68.0% | 74.5% |
| `mridangam:ta@B` | 53.5% | 45.5% | 52.5% | 50.0% |
| `mridangam:ta@C` | 57.5% | 41.5% | 53.5% | 57.5% |
| `mridangam:ta@C#` | 33.5% | 24.0% | 34.5% | 34.0% |
| `mridangam:ta@D` | 41.5% | 41.0% | 46.0% | 41.5% |
| `mridangam:ta@D#` | 67.0% | 58.0% | 66.5% | 71.0% |
| `mridangam:ta@E` | 70.0% | 55.5% | 72.5% | 64.0% |
| `mridangam:tha@B` | 34.0% | 30.0% | 35.5% | 36.5% |
| `mridangam:tha@C` | 39.0% | 35.0% | 39.0% | 23.0% |
| `mridangam:tha@C#` | 36.0% | 31.0% | 39.5% | 35.0% |
| `mridangam:tha@D` | 29.5% | 21.5% | 27.5% | 21.5% |
| `mridangam:tha@D#` | 48.5% | 38.0% | 41.0% | 51.5% |
| `mridangam:tha@E` | 81.5% | 80.0% | 81.0% | 86.5% |
| `mridangam:tham@B` | 32.0% | 26.5% | 30.5% | 32.0% |
| `mridangam:tham@C` | 29.5% | 24.0% | 18.0% | 33.5% |
| `mridangam:tham@C#` | 25.0% | 24.5% | 22.5% | 34.0% |
| `mridangam:tham@D` | 30.5% | 27.0% | 30.5% | 34.0% |
| `mridangam:tham@D#` | 67.5% | 58.5% | 70.0% | 54.5% |
| `mridangam:tham@E` | 62.0% | 64.0% | 66.0% | 57.0% |
| `mridangam:thi@B` | 37.0% | 30.5% | 29.0% | 43.5% |
| `mridangam:thi@C` | 34.0% | 22.5% | 33.0% | 28.0% |
| `mridangam:thi@C#` | 42.0% | 34.0% | 39.0% | 38.5% |
| `mridangam:thi@D` | 34.5% | 24.5% | 22.5% | 36.5% |
| `mridangam:thi@D#` | 62.0% | 51.0% | 63.0% | 62.0% |
| `mridangam:thi@E` | 54.0% | 56.5% | 53.5% | 56.0% |
| `mridangam:thom@B` | 27.0% | 24.5% | 40.5% | 23.0% |
| `mridangam:thom@C` | 22.0% | 25.0% | 17.0% | 34.5% |
| `mridangam:thom@C#` | 21.5% | 14.0% | 25.0% | 20.0% |
| `mridangam:thom@D` | 28.0% | 13.5% | 25.0% | 32.0% |
| `mridangam:thom@D#` | 55.0% | 47.0% | 54.0% | 43.5% |
| `mridangam:thom@E` | 88.5% | 85.0% | 89.5% | 88.0% |

Distinct strokes in the largest under-1% set: 2 of 3 classes.

## 3. Combined pool: current VCSL kit + mridangam (best tonic)

### Combined

Candidates (25): `agogo:Agogo_High`, `agogo:Agogo_Low`, `agogo:agogoBell3:legacy`, `cabasa:Cabasa1_Rub`, `cajon:Cajon_hit1`, `cowbell:Cowbell2_Double`, `cowbell:Cowbell2_Muted`, `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `snare:Snare4_rimshot`, `tom:TomL_rimS`, `woodblock:wood_click`, `mridangam:cha`, `mridangam:dheem`, `mridangam:dhin`, `mridangam:num`, `mridangam:ta`, `mridangam:tha`, `mridangam:tham`, `mridangam:thi`, `mridangam:thom`.

Model chosen at `air20`: `logreg@100`. Run time 2.3 min.

| Condition | logreg@50 | logreg@100 |
|---|---|---|
| digital | 93.5% | 93.5% |
| air30 | 91.1% | 91.8% |
| air20 | 90.8% | 91.3% |
| air10 | 88.6% | 89.1% |
| air20-codec | 89.8% | 90.5% |
| air20-hp300 | 90.3% | 90.6% |
| air20-hp800 | 90.6% | 91.6% |

Full set worst pairwise confusion at `air20`: 21.5%. Worst pairs (true → heard):

- `mridangam:tham` → `mridangam:thom`: 21.5%
- `mridangam:thi` → `mridangam:ta`: 17.0%
- `mridangam:thom` → `mridangam:dheem`: 14.0%
- `mridangam:thom` → `mridangam:tham`: 12.5%
- `mridangam:tham` → `mridangam:dheem`: 11.5%
- `mridangam:dheem` → `mridangam:thom`: 10.0%

**Largest set with every pairwise confusion under 1% at `air20`: 15 strokes** — `agogo:Agogo_High`, `agogo:Agogo_Low`, `agogo:agogoBell3:legacy`, `cajon:Cajon_hit1`, `cowbell:Cowbell2_Double`, `cowbell:Cowbell2_Muted`, `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `tom:TomL_rimS`, `woodblock:wood_click`, `mridangam:ta`.

Best 16: `agogo:Agogo_High`, `agogo:Agogo_Low`, `agogo:agogoBell3:legacy`, `cabasa:Cabasa1_Rub`, `cajon:Cajon_hit1`, `cowbell:Cowbell2_Double`, `cowbell:Cowbell2_Muted`, `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `tom:TomL_rimS`, `woodblock:wood_click`, `mridangam:ta`.

| Condition | Held-out takes | Worst pair, held-out | Seen takes |
|---|---|---|---|
| digital | 99.8% | 0.5% | 99.9% |
| air30 | 99.6% | 1.5% | 100.0% |
| air20 | 99.6% | 1.5% | 99.9% |
| air10 | 99.4% | 1.5% | 99.8% |
| air20-codec | 99.7% | 1.0% | 99.8% |
| air20-hp300 | 99.6% | 1.0% | 99.7% |
| air20-hp800 | 99.7% | 1.0% | 99.7% |

Best 8: `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerL:LShaker_Shake1D`, `snare:Snare2_HitSN`, `tom:TomL_rimS`, `woodblock:wood_click`, `mridangam:ta`.

Per-stroke accuracy, full set, held-out takes:

| Stroke | air20 | air10 | air20-hp300 | air20-hp800 |
|---|---|---|---|---|
| `agogo:Agogo_High` | 100.0% | 98.5% | 99.0% | 100.0% |
| `agogo:Agogo_Low` | 100.0% | 98.5% | 98.5% | 100.0% |
| `agogo:agogoBell3:legacy` | 100.0% | 97.5% | 99.5% | 100.0% |
| `cabasa:Cabasa1_Rub` | 99.0% | 100.0% | 100.0% | 100.0% |
| `cajon:Cajon_hit1` | 98.0% | 98.0% | 99.0% | 100.0% |
| `cowbell:Cowbell2_Double` | 99.0% | 99.5% | 98.5% | 100.0% |
| `cowbell:Cowbell2_Muted` | 100.0% | 99.0% | 99.5% | 99.5% |
| `cymbal:susCymb1_hit_bell:choked` | 100.0% | 99.5% | 100.0% | 99.5% |
| `cymbal:susCymb1_hit_stick:choked` | 100.0% | 100.0% | 100.0% | 100.0% |
| `hihat:HiHat_HitLoose:choked` | 99.0% | 100.0% | 100.0% | 99.5% |
| `shakerL:LShaker_Shake1D` | 99.5% | 99.5% | 100.0% | 100.0% |
| `shakerS:ShakerLowFaster_Down` | 99.0% | 98.5% | 100.0% | 99.0% |
| `snare:Snare2_HitSN` | 100.0% | 100.0% | 99.5% | 100.0% |
| `snare:Snare4_rimshot` | 96.0% | 94.0% | 90.0% | 99.5% |
| `tom:TomL_rimS` | 99.5% | 100.0% | 98.5% | 99.5% |
| `woodblock:wood_click` | 99.5% | 99.5% | 99.0% | 100.0% |
| `mridangam:cha` | 89.0% | 79.5% | 86.0% | 89.0% |
| `mridangam:dheem` | 78.0% | 64.0% | 82.5% | 72.0% |
| `mridangam:dhin` | 77.5% | 80.5% | 75.0% | 79.0% |
| `mridangam:num` | 91.0% | 89.5% | 82.0% | 97.0% |
| `mridangam:ta` | 86.5% | 76.0% | 86.5% | 87.0% |
| `mridangam:tha` | 92.0% | 86.5% | 96.0% | 85.5% |
| `mridangam:tham` | 51.0% | 52.0% | 50.5% | 45.0% |
| `mridangam:thi` | 65.0% | 62.5% | 64.5% | 64.5% |
| `mridangam:thom` | 65.0% | 54.0% | 60.5% | 73.5% |

- Best 16: 1 mridangam strokes.
- Best 8: 1 mridangam strokes.
- Largest under-1% set: 15 strokes, 1 of them mridangam.

