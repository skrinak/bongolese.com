# M0 research spikes

> **Status:** In-progress

The execution record for milestone M0 in [`docs/PRD.md`](../docs/PRD.md) section 9. Section status
lives in [`tasks.md`](../tasks.md); this record holds the scope, the exit criteria, and the verdicts
once each spike reports.

## Scope

| Spike | Question it answers | Code | Evidence |
|---|---|---|---|
| S1 Text to IPA | Which G2P engine serves which languages, and how well? | `utils/g2p_bakeoff/` | `decisions/evals/2026-11-27-g2p-bakeoff.md` |
| S2 Stroke separability | Which VCSL strokes stay distinguishable through a phone speaker, a room and a microphone? Can the claves be heard under the data strokes? | `utils/strokelab/` | `decisions/evals/2026-11-27-stroke-separability.md` |
| S3 Timelines | Which traditional timelines can carry a language, and does a codebook with safe distances exist? | `utils/timelines/` | `decisions/evals/2026-11-27-timeline-codebook.md` and [`2026-11-27 - Timeline sources and codebook rules.md`](2026-11-27%20-%20Timeline%20sources%20and%20codebook%20rules.md) |
| S4 Real hardware | Do the simulated results hold on real phones and laptops? | `utils/strokelab/` | The user's recordings, analysed by the hardware test kit |
| S5 Open decisions | D1 accuracy, D2 licensing, D3 platform, D4 kit identity | none | One record per decision in `decisions/` |

Downloaded data (VCSL samples, WikiPron lists) lives in `scratch/`. It is re-fetched by the scripts
and is never tracked.

## Exit criteria

M0 is complete when all of these hold:

1. A data stroke alphabet is chosen, with its confusion measured in simulation **and** on at least
   one phone and one laptop.
2. A G2P stack is chosen for each language tier, with measured error rates.
3. A draft timeline codebook exists with a measured minimum distance between entries.
4. Every **[verify]** item in the PRD is confirmed, corrected, or explicitly carried into M1.
5. D1–D4 are each recorded as a decision.
6. `docs/PRD.md` is updated in the same change to reflect what M0 found.

## What only the user can do

- Run `runbooks/Hardware channel test.md` on their devices and hand back the recordings.
- Listen to the VCSL candidates and veto any stroke that sounds wrong for the kit.
- Make decisions D1–D4.

## Findings

### S1 Text to IPA — complete

Evidence: `decisions/evals/2026-11-27-g2p-bakeoff.md` (500 words per language; Swahili 307).

| Language | eSpeak NG | Epitran | CharsiuG2P | Best |
|---|---|---|---|---|
| English (US) | 15.7% | 19.2% | 21.0% | eSpeak NG |
| Spanish | 8.9% | 4.7% | 10.8% | Epitran |
| French | 5.8% | 22.2% | 3.4% | CharsiuG2P |
| Yorùbá | — | 13.6% | — | Epitran |
| Zulu | — | 8.6% | — | Epitran |
| Arabic | 16.8% | 35.7% | 54.7% | eSpeak NG |
| Mandarin | 57.5% | 28.3% | 21.4% | CharsiuG2P |
| Japanese (kana) | 19.1% | 7.2% | — | Epitran |
| Hindi | 30.8% | 37.0% | 18.0% | CharsiuG2P |
| Swahili | 45.4% | 36.0% | — | Epitran |

Folded phone error rate; a dash means the engine does not support the language.

- No engine covered all ten. Only Epitran covered Yorùbá, Zulu and Swahili.
- The figures overstate some errors and understate others. CharsiuG2P was trained partly on
  WikiPron, so its scores were optimistic. eSpeak NG's Mandarin tone notation and WikiPron's
  Swahili notation inflated those rows. Arabic headwords carry no short vowels, so every engine
  guessed them.
- Confirmed facts:
  - eSpeak NG 1.52.0 is GPL-3.0-or-later, has 140 voices, and emits IPA with `-q --ipa`.
  - Epitran 1.35.3 is MIT and covers 125 ISO codes.
  - PanPhon 0.22.2 is MIT.
  - CharsiuG2P is MIT and covers 74 language codes, not the ~100 the PRD repeated.

Verdict: a per-language engine choice behind a lexicon layer, with direct IPA input as the floor.
Error rates of 5–20% on single words were acceptable because the encoder shows the IPA and the user
can correct it; exact text is restored by the spelling residual (D1), not by G2P accuracy.

### S2 Stroke separability — complete in simulation

Evidence: `decisions/evals/2026-11-27-stroke-separability.md` and
`decisions/evals/2026-11-27-stroke-separability-drums.md`.

- **Samples:** VCSL supplied 240 real WAVs, not LFS pointers. Three were near-silent and two
  pairs were near-duplicates. Rolls and long shakes were excluded because their tails mask the
  next stroke, leaving 58 candidates.
- **Conga articulations:** `HitN` was the open tone (high confidence). `HitFM` was a muted or
  closed stroke, not a slap (medium confidence).
- **Alphabet size:** 13 strokes was the largest set with every pairwise confusion under 1% at
  20 dB SNR. The best 16-stroke set scored 98.3% on unseen takes.
- **Make-up of the best sets:** agogo bells, cowbells, darbuka, shakers, tambourine, clap and
  woodblock.
- **Drums:** the VCSL bongos and congas were mutually confusable, so no selected set contained
  one. A drum-only run kept just 3 drums under 1%.
- **Bass:** accuracy barely changed between a 300 Hz and an 800 Hz speaker roll-off, because
  the selected strokes carry almost no energy below 400 Hz. Phone-speaker bass is therefore not
  a constraint for this alphabet.
- **Template matching:** per-session templates alone reached 45–48%, so the decoder needs a
  trained classifier.
- **Clave coexistence:** reserved slots gave a 97.8% clave hit rate with 0.5% false alarms.
  Overlay fell to 91.4% and also degraded the data strokes. Only 83% of single cycles were
  perfect, so voting across cycles is required.
- **Limits:** all of this is a simulated channel. Train and test takes share VCSL's recording
  sessions.

Verdict: reserved timeline slots. The alphabet choice is blocked on D4, because the most separable
kit is bells and shakers, not the bongos and congas the product is named for.

### S3 Timelines — complete

Evidence: `decisions/evals/2026-11-27-timeline-codebook.md`, `specs/timelines/codebook.v0.json`
and [`2026-11-27 - Timeline sources and codebook rules.md`](2026-11-27%20-%20Timeline%20sources%20and%20codebook%20rules.md).

- **Codebook:** a 21-entry draft (v0.1.0) across 8-, 9-, 12- and 16-pulse meters.
- **Distance:** the minimum was 2 onset positions, at Ewe–Fon and among the Spanish, Portuguese
  and Lingala claves. Generated entries were at least 4 apart.
- **Traditional patterns:** the PRD's son clave, rumba clave and standard pattern were correct.
  The Arará attribution still rests on a single secondary list. Palo, bembé and Arará patterns
  were excluded as religious.
- **Indian tala:** a tala is a counted cycle, not a played pattern, so Hindi got a derived
  pattern.
- **Browser capture:** Chrome may still apply processing with all three constraints set to
  false. Firefox honours them. No current source was found for Safari or iOS.

Verdict: the codebook is workable with cross-cycle voting. Traditional-pattern pairs at distance 2
were an accepted risk, to be measured in M3.

### S4 Real hardware — waiting on the user

The kit is ready: `runbooks/Hardware channel test.md`. Its self-test passed on synthetic input.

### S5 Open decisions

- D1 decided: exact text, recorded in
  [`2026-11-27 - D1 Decode to exact text.md`](2026-11-27%20-%20D1%20Decode%20to%20exact%20text.md).
- D2, D3 and D4 are open. D4 now has evidence behind it (S2).
