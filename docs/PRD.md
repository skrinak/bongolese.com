# Bongolese — Product Requirements and Build Plan

Status: draft v0.1 · 2026-11-27. First app built: see [`docs/codec.md`](codec.md) for the codec as implemented, and `frontend/web/` and `backend/lambda/g2p/` for the code.

## 1. Summary

Bongolese turns text into hand percussion and back again. A user types a phrase; the app converts it to International Phonetic Alphabet (IPA) phonemes, maps each phoneme to a short figure of hand-drum strokes, and plays it as a groove. A second device (or the same one) records that audio and decodes it back into the original text.

Three properties define the product, in priority order:

1. **Round-trip accuracy.** What is decoded equals what was typed.
2. **Language breadth.** Anything that can be written in IPA can be encoded; text input works for every language we can convert to IPA automatically.
3. **Musicality.** The output sounds like a percussionist playing, not a modem.

These pull against each other (the most decodable signal is not the most pleasant), so most of this plan is about where each one wins.

## 2. Research findings

Items marked **[verify]** come from secondary sources or memory and must be confirmed in the research spikes (section 9, M0).

### 2.1 Text to IPA (G2P)

| Tool | Coverage | Licence | Notes |
|---|---|---|---|
| eSpeak NG | 140 voices (languages and accents) in 1.52.0; none for Yorùbá, Zulu or Xhosa | GPL-3.0-or-later | Rule-based, fast. IPA output with `-q --ipa`; `--sep` and `--tie` control phoneme separation. WebAssembly ports exist (ChromeOS ships one) but there is no official WASM release. |
| Epitran | 125 ISO codes (159 mapping files) in 1.35.3 | MIT | Rule-based, Python. Strongest on languages with regular spelling. English needs Flite's `lex_lookup`. Pairs with PanPhon. |
| CharsiuG2P | 74 language codes (its `lang_list.txt`), not the ~100 often cited | MIT | Neural (ByT5). Trained partly on WikiPron. Community ONNX exports exist; the model card self-reports ~135 ms per word on one CPU thread, so it is too slow to be the only path. |
| WikiPron | 165 languages / 1.7M pairs in the 2020 paper; 348 languages / 5M+ pairs in the 2.1.0 release notes | Tool Apache 2.0; data under Wiktionary terms | A lexicon, not a converter. Useful as a dictionary layer and as test data. |

Consequences:

- No single tool covers every language well. We need a **layered G2P**: lexicon lookup first, then a rule-based engine, then a neural fallback.
- **eSpeak NG's GPL licence is an architecture decision.** Shipping it to the browser as WASM means distributing GPL code, which obliges the client to be GPL-compatible. Running it on a server does not. See decision D2.
- **Measured in M0 (S1):** the best engine per language ranged from 3.4% phone error (French, CharsiuG2P) to about 36% (Swahili, Epitran, inflated by notation differences), and no engine covered all ten test languages. Only Epitran covered Yorùbá, Zulu and Swahili. The stack is therefore chosen per language: a lexicon first, then the measured best engine. Details: [`decisions/2026-11-27 - M0 research spikes.md`](../decisions/2026-11-27%20-%20M0%20research%20spikes.md).
- **Direct IPA input** costs almost nothing and is the only way to honour "as many languages as IPA supports" literally. G2P coverage (~100+ languages) is the practical limit for typed text.

### 2.2 The size of the sound inventory

- The IPA chart has roughly 107 base letters, 31 diacritics and 17 suprasegmental signs.
- PHOIBLE 2.0 catalogues 3,183 distinct segment types across 3,020 inventories covering 2,186 languages. Most of those segments are a base letter plus diacritics.
- PanPhon maps over 5,000 IPA segments onto 21 articulatory features (place, manner, voicing and so on). Licence MIT (0.22.2).

Consequence: we cannot give each segment its own drum sound. No classifier separates thousands of percussive timbres, and no listener would enjoy it. The code must be **compositional**: a small set of strokes, combined into figures, with diacritics as modifier figures (the same idea as Unicode combining marks).

### 2.3 IPA back to text is lossy

- IPA discards spelling: *there/their/they're* are one phoneme string. It also discards capitalisation, punctuation, digits and emoji.
- The best published multilingual phoneme-to-grapheme model found (PolyIPA, 2024) reports a character error rate of 0.026 with top-3 beam search; a secondary summary gives 0.055 as the mean. Either way, a model cannot give exact recovery.

Consequence: **a phoneme-only signal cannot return the original text exactly.** The signal must carry extra information. This is the central design problem; see section 4.4 and decision D1.

### 2.4 Data over sound

- ggwave, the best-known open implementation, sends 8–16 bytes per second using multi-tone FSK, Reed–Solomon error correction, and start/end marker sounds.
- It is robust but sounds like a modem. Bongolese accepts a lower data rate in exchange for sounding musical, and borrows the framing ideas: markers, error correction, checksum.

### 2.5 Recognising percussion strokes

- A 2015 study classified 13 tabla strokes at over 98% accuracy using a small feed-forward network on isolated, cleanly played strokes.
- Results drop sharply on real performances and unseen instruments (later work reports F-scores of 70–79 and narrows to four stroke classes).
- A NIME 2015 system classifies hand-drum strokes in real time from 50 ms of audio, and notes that simple amplitude thresholding is enough for onset detection in a controlled single-instrument setting.

Consequence: our case is the easy end of this problem, because **we choose the samples and play them back exactly**. Around 12–16 stroke classes is a realistic alphabet. Decoding a human playing real drums is the hard end and is a stretch goal, not v1.

### 2.6 Precedent in drum languages

- The Yorùbá dùndún (talking drum) imitates the three tones and glides of spoken Yorùbá; it carries pitch contour, not individual phonemes.
- The related bàtá drums use strokes as a code that translates into Yorùbá.

Consequence: both of our mechanisms have a tradition behind them: a stroke code for segments (bàtá) and pitch movement for tone (dùndún). The tone idea is a natural fit for tonal languages in a later phase. The product should credit these traditions and not present itself as inventing drum speech.

### 2.7 Browser audio

- Microphone capture applies echo cancellation, noise suppression and automatic gain control by default. All three damage percussive transients and must be requested off. Firefox honours the constraints; Chrome has open reports of processing still applied with all three set to false; no current source covers Safari or iOS. The client requests all three off, reads back `getSettings()`, and the classifier is trained on processed audio too. **[verify on devices in S4]**
- AudioWorklet runs processing off the main thread with a budget of about 3 ms per render quantum at 44.1 kHz. Onset detection fits; neural inference should run in a worker.
- Spectral flux with an adaptive threshold is the standard onset detector and has JavaScript implementations.
- Mobile Safari mutes Web Audio when the ringer switch is on silent, and only starts audio
  inside a user gesture. The client therefore unlocks its audio context synchronously in the tap
  and sets `navigator.audioSession.type = "playback"` where available. This fix was deployed on
  2026-11-27 and still needs confirmation on the owner's phone.
- Small phone speakers reproduce little low bass, so strokes must not be distinguished by low-frequency content alone. No reliable measurement was found; we measure this ourselves in M0.

### 2.8 Sample library

The stroke samples come from **VCSL, the Versilian Community Sample Library** (<https://github.com/sgossner/VCSL>).

- Licence: CC0, confirmed on the repository. Samples can be shipped, modified and redistributed with no attribution requirement.
- Format: raw WAV files in a plain folder tree; about 4 GB and 4,231 files in total. Only the percussion folders are used.
- Hand percussion found in the file listing:

| Instrument | Articulations | Files |
|---|---|---|
| Bongos (high and low) | open hit, muted hit, roll | 28 |
| Congas (quinto, conga, tumba) | two hit types per drum (`HitN`, `HitFM`) | 34 |
| Darbuka | five hit types | 20 |
| Frame drum (large and small) | hit, muted hit, hand | 18 |
| Cajón | three hit types at several dynamics | 18 |
| Small shaker | slap, up and down strokes, roll | 16 |
| Claves, woodblock, slit drum, claps | hits at several dynamics | 38 |

Limits:

- No slaps or bass tones on bongos and congas.
- Most articulations have only two to six takes, so round-robin variety is thin.
- Measured in M0 (S2): 240 real WAV files; three are near-silent and two pairs near-duplicates. Conga `HitN` is the open tone; `HitFM` is a muted or closed stroke, not a slap (medium confidence).
- **The VCSL bongos and congas are mutually confusable after the channel.** The most separable strokes are agogo bells, cowbells, darbuka, shakers, tambourine, clap and woodblock (4.2).

Fallback: FreePats World and Rare Percussion (also CC0; its conga is partly built from VCSL). Gaps that neither fills are recorded for the project.

### 2.9 Timelines and claves

- Much West and Central African music, and the Afro-Cuban music descended from it, is organised around a **timeline**: a short repeating pattern on a bell or claves that every other part is heard against.
- The best-known are the seven-stroke "standard pattern" in a 12-pulse cycle (`x.x.xx.x.x.x`), and son clave (`x..x..x...x.x...`) and rumba clave (`x..x...x..x.x...`) in a 16-pulse cycle.
- The standard pattern is shared widely. It is the Agbekor bell in Ewe music, is common in Yorùbá music, and in Cuba appears in Lucumí (Yorùbá-derived), Arará (Fon-derived) and Congo (Bantu-derived) repertoires. The Cuban attributions come from a secondary list. **[verify against an ethnomusicology source]**
- Toussaint showed that many traditional timelines (over forty) are "Euclidean rhythms": the patterns that spread k onsets as evenly as possible over n pulses. This gives a principled way to generate new timelines that still sound like timelines.
- Capacity is not a constraint: there are 792 ways to place 7 onsets in 12 pulses and 4,368 ways to place 5 in 16.

Consequences:

- A timeline is a natural carrier for the language tag. It is heard continuously, it is rhythm and not timbre, and it doubles as a tempo reference for the decoder.
- Traditional timelines alone cannot identify languages one-to-one. Several traditions share one pattern, and most of the world's languages have no clave tradition at all. The codebook must combine traditional patterns with generated ones (4.9).
- Some of these rhythms are liturgical. Using them as labels needs care and consultation (section 10).

### 2.10 Indian percussion samples

Researched on 2026-11-27 for a second kit (4.2):

- **CompMusic Mridangam Stroke Dataset:** 7,162 isolated strokes, 10 stroke types at 6 tunings,
  recorded at 44.1 kHz in a semi-anechoic studio, 143 MB. Its Zenodo record gives the licence as
  **CC BY-NC 4.0**. One secondary source claims CC BY 3.0, but the record is authoritative.
  Usable for research; it can ship only if Bongolese stays non-commercial.
- **Freesound:** scattered single recordings, some CC0 (one ghatam and morsing improvisation) and
  some CC BY. Nothing systematic.
- **Commercial packs** (Splice South Indian Percussion, Distant Rhythms India): broad coverage, but
  they usually forbid redistributing raw samples, which a web app does by serving its WAVs.
- **Not found:** any open source for pakhawaj, thavil or chenda.

Consequence: a full Indian kit needs new recordings. D5 settled on volunteer recordings under a CC0 contributor agreement.

The separability test on the mridangam dataset (`decisions/evals/2026-11-27-mridangam-separability.md`):

- **Mridangam alone:** at most 3 strokes stay under 1% pairwise confusion (dheem, num, ta).
- **Combined with the current kit:** only ta joins the best 16.
- **Viable strokes:** treble strokes (num, ta, tha; cha borderline).
- **Not viable:** bass strokes (thom, tham, dheem), which blur on phone speakers.

Recording targets and the strokes set aside for later are in
[`decisions/2026-11-27 - Indian kit stroke targets.md`](../decisions/2026-11-27%20-%20Indian%20kit%20stroke%20targets.md).
The prioritised recording list for musicians, covering Indian and other world percussion with
strokes, recording guidelines and the CC0 terms, is
[`vision/Percussion recording wishlist.md`](../vision/Percussion%20recording%20wishlist.md).

## 3. Users and use cases

- **Curious and playful users:** type a name or message, hear it as a drum phrase, send it to a friend who decodes it.
- **Language and music learners:** see IPA next to the strokes; hear how languages differ rhythmically.
- **Musicians and educators:** export phrases as audio or MIDI to play, loop or teach.

Not in scope for v1: secrecy (this is an encoding, not encryption), long documents, and decoding human performers.

## 4. Product design

### 4.1 Pipeline

```
ENCODE  text ──G2P──▶ IPA ──codec──▶ stroke sequence ──arranger──▶ audio
                │                        ▲
                └── spelling residual ───┘   (exact-text layer)

DECODE  audio ──onsets──▶ stroke classes ──grid + error correction──▶ IPA + residual ──▶ text
```

### 4.2 The stroke alphabet

**Measured in M0 (S2, simulated channel):** 13 strokes is the largest VCSL set with every pairwise confusion under 1% at 20 dB SNR; the best 16-stroke set scores 98.3% on unseen takes. None of the selected strokes is a bongo or conga, and a drum-only kit keeps only 3 drums under 1%. D4 (decided 2026-11-27) added drum-kit sounds to the pool. With them, the largest set under 1% pairwise confusion is 24 strokes, and the provisional M1 alphabet is the most separable 16: 99.6% per stroke at 20 dB SNR on unseen takes, including 6 kit sounds (snare hit and rimshot, choked cymbal bell and stick, choked hi-hat, low-tom rim) and no kick or tom head, because those depend on bass a phone speaker cannot play. Pending the owner's audition and the hardware test. Evidence: `decisions/evals/2026-11-27-stroke-separability-kit.md`. Evidence: `decisions/evals/2026-11-27-stroke-separability.md`.

A set of about 13–16 strokes chosen for two things: they are easy to tell apart after passing through a phone speaker, a room and a microphone, and they sound good together as one kit. The candidate pool is what VCSL provides (2.8), roughly 30 strokes; the M0 separability experiment selects the final set:

| Family | Candidate strokes (from VCSL) |
|---|---|
| Bongos (high and low) | open hit, muted hit, roll, on each drum |
| Congas (quinto, conga, tumba) | two hit types on each drum |
| Darbuka, frame drum, cajón | sharp and low hits that stand in for the slaps and bass tones VCSL's bongos and congas lack |
| Colour | shaker strokes, woodblock, claves, slit drum, claps |

Selection method: take the VCSL candidates, simulate the channel (band-limiting, reverb, noise, lossy compression), measure the confusion matrix, and keep the largest subset whose pairwise confusion is under target. The kit is tuned to a pentatonic set so any sequence is consonant.

#### Second kit: Indian percussion (planned)

Requirement F6 asks for at least two kits that decode identically. The second draws on Indian
percussion:

- **Instruments:** tabla bols (na/ta, tin, tun, te, ge/ghe, ka, and combined strokes such as dha);
  pakhawaj; mridangam (tha, thi, nam, dheem, chapu, gumki); ghatam; kanjira; morsing; and folk,
  temple and festive drums such as dhol, dholak, thavil, chenda, nagara, khol, damaru and manjira.
- **Same roles:** it fills the same 16 roles as the first kit. The codec, the symbol table and the
  timeline codebook are unchanged.
- **Timeline instrument:** a manjira or similar cymbal can replace the claves, if it tests as
  distinct from the data strokes.
- **Kit identification:** the decoder recognises the kit from the opening call, which plays all 16
  strokes in order. Each kit has its own templates and classifier.
- **Selection:** the M0 separability method, run on a candidate pool of the strokes above.
- **What M0 predicts:**
  - Bass-head strokes (bayan, thoppi) and gumki slides sit below about 300 Hz, where phone
    speakers are weakest, like the kick drum in the first kit.
  - Morsing's sustain would mask the next stroke unless choked.
  - The surviving 16 are therefore likely to lean towards treble strokes: the dayan bols, the
    mridangam's right head, ghatam, kanjira slaps, thavil and chenda sticks.
- **Measured on mridangam (2.10):** the prediction held. Treble strokes survived and bass strokes
  did not, so the kit must be multi-instrument and attack-led. The stroke targets are recorded in
  a decision record.

### 4.3 Phoneme to stroke mapping

Each IPA base letter maps to a **figure of two strokes** (16 × 16 = 256 figures; with the 13-stroke set, 13 × 13 = 169, which still covers the 107 base letters, 31 diacritics, 17 suprasegmentals and a few control symbols). Diacritics are separate figures that follow their base.

The mapping follows articulatory features so that similar sounds get similar figures. The draft below assumes pitched drums; if D4 settles on the wider kit, pitch is carried by bell and drum register instead. This makes the system learnable, and it makes errors land on near neighbours. Draft scheme:

| Feature | Carried by | Example |
|---|---|---|
| Consonant vs vowel | First stroke family: struck/dry for consonants, open/ringing for vowels | /p/ starts with a sharp dry hit, /a/ with an open tone |
| Manner | First stroke type | plosive = sharp hit (darbuka or cajón); nasal = open tone; fricative = shaker or brush; trill = roll; click = woodblock |
| Place of articulation | Drum pitch, front of mouth = high, back = low | /p/ on high bongo, /k/ on conga, /ʔ/ on bass |
| Voicing | Second stroke muted vs ringing | /t/ vs /d/ |
| Vowel height and backness | Pitch and drum of the two strokes | /i/ high-high, /u/ high-low, /a/ low-low |
| Stress, length, tone | Modifier figures; later, pitch glides in the dùndún manner | ˈ ː ˥ |

Fixed-length figures keep decoding simple and stop one error from shifting everything after it. A variable-length code (one stroke for the most frequent phonemes) would be faster and more varied rhythmically; it is deferred until the fixed code is proven.

### 4.4 Getting the exact text back (decision D1)

Options considered:

| Option | Exact text? | Sounds like language? | Cost |
|---|---|---|---|
| A. Phonemes only, model guesses spelling | No (2.3) | Yes | Shortest |
| B. Encode UTF-8 bytes directly | Yes | No. IPA plays no part, every language sounds like noise | Medium |
| **C. Phonemes plus spelling residual (recommended)** | Yes | Yes | Phoneme length plus a short tail |

**Decision: C** (D1, decided 2026-11-27). Both sides run the same deterministic phoneme-to-text function. The encoder compares its output to the real text and transmits only the corrections (spelling choices, capitals, punctuation, digits) as a short closing "fill" on a distinct part of the kit. Where spelling is regular (Spanish, Finnish, Swahili) the residual is nearly empty; for English it is larger.

Risks of C: both sides need the identical P2G version (carried in the header), and the residual is fragile if the phoneme layer has errors (so it sits behind the same error correction). Fallback if C proves too brittle: send the full text in the tail (option B as a second section), at the cost of roughly doubling phrase length.

The decoder always shows the IPA as well, so a phoneme-level result is visible even if the residual fails.

### 4.5 Frame format

0. **Timeline.** The language's clave pattern (4.9) starts one cycle before the call and repeats to the end of the phrase. It carries the language tag and gives the decoder a continuous tempo reference.
1. **Call (preamble).** A fixed, recognisable riff that plays every stroke in the alphabet once in a known order. It marks the start and the downbeat, and lets the decoder calibrate its stroke templates to this speaker and room. It is also the product's sonic signature.
2. **Header.** Codec version, length, P2G version, and a short check value for the language tag that the timeline carries.
3. **Body.** Phoneme figures. Word boundaries are rests, which also resynchronise the grid.
4. **Fill.** Spelling residual, Reed–Solomon parity and a checksum.
5. **Response (end marker).** A closing figure.

Indicative rate: sixteenth notes at 120 BPM is 8 strokes per second, so 4 phonemes per second before overhead. "Hello world" (8 phonemes) is about 2 seconds of body plus roughly 3 seconds of call, header and fill. This is slower than ggwave by design. Timeline slots are reserved (4.9, measured in M0), so a five-stroke clave in a 16-pulse cycle leaves 11 data slots in 16, which lowers the rate to about 2.75 phonemes per second.

### 4.6 Musicality rules

The rule that makes accuracy and pleasantness compatible: **information lives in two places only: which stroke is played on which grid slot (the text), and which timeline pattern and meter the phrase is played in (the language, 4.9). Everything else is free for expression.**

- Free dimensions: velocity and accents, swing and micro-timing within about ±15 ms, round-robin sample variation within a stroke class, stereo placement, room reverb at playback.
- Phrasing from the language itself: word boundaries become rests, primary stress becomes an accent, sentence ends get a longer pause.
- Code assignment is optimised so the most frequent phonemes and phoneme pairs produce idiomatic patterns, with no long runs of one stroke.
- Tempo 90–130 BPM; user-selectable kits and swing amount, which all decode identically. Meter and timeline are not a user choice: the language sets them (4.9).
- No backing track beyond the timeline in v1: anything not carrying data is interference for the decoder.

Acceptance is by listening test, not opinion (section 7).

### 4.7 Decoder

1. Capture with echo cancellation, noise suppression and gain control off; 44.1 or 48 kHz mono.
2. Onset detection by spectral flux with an adaptive threshold, in an AudioWorklet.
3. Timeline detection: find the repeating clave pattern, estimate tempo and cycle length from it, and match it to the nearest codebook entry to get the language. Then preamble search and template calibration from the call.
4. For each onset, a 50 ms log-mel window goes to a small CNN (ONNX Runtime Web, in a worker), combined with the calibrated templates.
5. Grid alignment turns onsets into slots, tracked against the timeline throughout; missing or extra onsets become erasures.
6. Reed–Solomon correction, checksum (which also covers the language read from the timeline), then figures to IPA, IPA plus residual to text.
7. Output: text, IPA, a confidence indicator, and a clear failure state. A failed checksum never shows as a confident wrong answer.

Decoding from an uploaded audio file uses the same path.

### 4.8 User interface (v1)

- **Compose:** text box, language picker (auto-detected), live IPA line, play button, animated stroke notation that highlights each phoneme as it sounds.
- **Listen:** microphone button, audio-file picker (any format the browser decodes, including M4A
  from phone voice memos and Messages), live onset display, a player for the recording or file being
  decoded, decoded text and IPA.
- **Share:** export WAV/MP3 and a link that replays the phrase; MIDI export later.
- **Command line:** `npm run render-phrase` in `frontend/web/` renders a phrase with the app's own
  codec and kit and writes it only if it decodes back to the exact text; `--verify` decodes a WAV.
  The sample recording and notation for the Wikipedia article (Sonnet 18, line 1) were made this
  way and live in [`docs/media/`](media/).
- Direct IPA input mode with an on-screen IPA keyboard.
- **Home:** a short introduction (what Bongolese is, three steps to use it) above Compose.
- **Help:** a page covering using the app, how it works, languages and rhythms, troubleshooting,
  privacy and credits, plus the sample-contribution form (F9) with recording guidelines and the
  CC0 dedication.

### 4.9 Timing as the language indicator

Wherever possible, the language of a phrase is told by its timing, not by data strokes. A listener or a decoder should be able to tell which language is playing from the rhythm alone, before reading a single phoneme.

**Three levels of timing carry the language:**

| Level | What varies | Example |
|---|---|---|
| Meter | Cycle length and subdivision: 12-pulse, 16-pulse, and uneven cycles (7, 9) where a region's music uses them | Ewe in a 12-pulse cycle; Spanish in a 16-pulse cycle |
| Timeline | The clave pattern inside the cycle, played on claves throughout the phrase | Standard pattern vs son clave vs rumba clave |
| Phrasing | How phoneme figures sit against the timeline: stressed syllables on timeline strokes, long vowels and geminates given an extra slot | Later phase; not needed for language identification |

**The timeline codebook** maps each language to one meter and one pattern:

- Where a language has a living percussion tradition with a documented timeline of its own, that pattern is used.
- Languages whose traditions share a pattern (2.9) get that pattern in distinct rotations or with one stroke displaced, so relatives sound related but remain separable.
- All other languages get generated patterns, Euclidean or near-Euclidean, grouped so that a language family shares a meter and onset count.
- Patterns are chosen to differ from each other in at least two onset positions, so one missed or spurious clave stroke cannot turn one language into another.
- Direct IPA input, which has no language, uses a reserved neutral pattern.

**How the timeline coexists with the data strokes** (an M0 and M3 experiment):

| Option | Effect |
|---|---|
| **Reserved slots (chosen)** | Data strokes never fall on timeline slots. Decoding stays one-sound-at-a-time; the rate drops by the share of slots reserved. In M0 simulation: 97.8% clave hit rate, 0.5% false alarms |
| Overlay (rejected in M0) | Timeline and data strokes may coincide. Full rate, but the classifier must separate two simultaneous sounds. Measured: 91.4% clave hit rate, and data accuracy on clave slots down to 93% |

The claves are reserved for the timeline and are not part of the data alphabet.

**Safeguards.** The timeline repeats many times in a phrase, so the decoder votes across cycles. The header carries a short check value for the language and the checksum covers it, so a misread timeline produces a reported failure, not text decoded in the wrong language.

**What this does not claim.** In the source traditions, rhythm carries meaning in ways far richer than a language label. Bongolese borrows the idea that timing tells you what you are listening to; it does not reproduce any tradition's actual drum speech.

## 5. Architecture

The repository is empty, so this is greenfield.

| Part | Choice | Why |
|---|---|---|
| Client | TypeScript (strict), Vite, React, installable PWA | Runs everywhere bongolese.com does |
| Native apps | The same client wrapped with Capacitor for iOS and Android, plus a native raw-capture plugin per platform (proposed in D3) | Raw microphone capture on phones without browser voice processing |
| UI components | MUI v9 (`@mui/material` `^9`) as the only component library; stroke notation, onset display and IPA keyboard are custom components on the MUI theme | Decided in [`decisions/2026-11-27 - Use MUI v9 for the web client.md`](../decisions/2026-11-27%20-%20Use%20MUI%20v9%20for%20the%20web%20client.md) |
| Codec | Pure TypeScript package with no DOM or audio dependencies, plus a written spec and test vectors | Testable in isolation; reusable by a future native app or CLI |
| Audio out | Web Audio API, sample-accurate scheduling | Tight timing is what the decoder relies on |
| Audio in | Web: getUserMedia → AudioWorklet (onsets) → Worker (classifier via ONNX Runtime Web). Native: the capture plugin feeds the same onset and classifier code | Keeps the 3 ms audio budget |
| G2P service | Deployed: Python Lambda (arm64 container image: Debian trixie, eSpeak NG 1.52.0, Epitran) behind API Gateway stage `v0`, stack `BongoleseG2p` in us-east-1, CORS limited to the web origin, 5 req/s. eSpeak NG for 7 languages, Epitran for 8; no lexicon layer or neural fallback yet | Keeps GPL code off the client (D2); lets engines change without a client release |
| Sample contributions | Help page form → `POST /contributions` (Lambda, stack `BongoleseContributions`) validates metadata and acceptance of the contributor agreement (version and SHA-256 of the exact text), then the browser uploads through a presigned POST into a private bucket. An EventBridge rule emails the maintainer through SNS; the address is supplied at deploy time (`BONGOLESE_NOTIFY_EMAIL`) and kept out of this public repository | Grows the vocabulary (D5) with contributor-owned, CC0 samples |
| Offline English | Proposed for the native apps: a CMUdict-based lexicon in the client, looked up before the service ([record](../decisions/2026-11-27%20-%20English%20lexicon%20in%20the%20client%20for%20offline%20use.md)) | Text on phones without a connection, with no GPL code |
| Hosting | https://bongolese.com: static build in private bucket `bongolese-web-563334150189`, served by CloudFront distribution `E241EPMULUHN40` through origin access control, with an ACM certificate (bare domain and `www`), Route 53 alias records, a `www` → bare-domain redirect function, managed security headers and hash routes; stack `BongoleseWeb`. The old test address redirects here | Own domain and distribution; APIs allow only this origin |
| Research tooling | Python: librosa, PyTorch, a channel simulator | Stroke selection, classifier training, regression benchmarks |
| Samples | Kit 1: VCSL (CC0), exported by `utils/strokelab` into `frontend/web/public/kit/v0/`. Kit 2 (Indian percussion): volunteer recordings under the CC0 contributor agreement (D5) | Clean licensing for redistribution (2.8, 2.10) |

Encoding needs the G2P service; decoding and direct-IPA encoding work offline.

## 6. Requirements

### Functional

- F1. Encode typed text in a supported language to a percussion phrase and play it.
- F2. Encode direct IPA input for any IPA-representable sound.
- F3. Decode a phrase from the microphone or an audio file to text and IPA.
- F4. Recover the exact original text, including case, punctuation and digits (after M4).
- F5. Detect and report decode failure; never present unverified text as correct.
- F6. Offer at least two kits that are decode-compatible.
- F9. Accept sample contributions with metadata and explicit, recorded acceptance of the contributor agreement (CC0 1.0), store them privately, and notify the maintainer on each upload.
- F8. Indicate the language by timing: each supported language plays in its own meter and timeline pattern, and the decoder identifies the language from them (4.9).
- F7. Export and share phrases.

### Non-functional

- N1. Codec is versioned; old recordings stay decodable.
- N2. Text is sent only to our own G2P service; microphone audio never leaves the device. Contributed samples and contributor details are stored privately and used only to build kits and credit contributors.
- N3. Playback starts within 500 ms of pressing play for a cached language.
- N4. Works in current Chrome, Safari and Firefox, desktop and mobile, and as iOS and Android apps.
- N5. Accessible: visual notation mirrors audio; decode works from files for users who cannot use a microphone.

## 7. Success measures (proposed targets)

| Measure | Target |
|---|---|
| Digital loopback (audio file in, no air) | 100% exact phrases across the test corpus |
| Over the air, quiet room, laptop to phone at 1 m | ≥ 99% exact phrases |
| Over the air, café-level noise, phone to phone at 0.5 m | ≥ 95% exact phrases |
| Wrong text shown as correct | < 0.1% (checksum-gated) |
| Language identified from the timeline alone | ≥ 99.9% over the air in a quiet room; listeners tell apart the timelines of the 20 launch languages above chance in a listening test |
| G2P coverage | 20 languages at launch with reviewed quality; 100+ available as "beta" |
| Pleasantness | Mean opinion score ≥ 4.0 / 5 from ≥ 30 listeners, and preferred over a ggwave-style signal by ≥ 90% |
| Phrase length | A 10-word English sentence in under 20 seconds |

The test corpus is fixed early: phrases per language drawn from WikiPron-covered vocabulary, plus adversarial cases (homophones, numerals, mixed scripts, emoji).

## 8. Decisions needed

- **D1. What "accurate" means.** Decided 2026-11-27: exact text via phonemes plus spelling residual (4.4). See [`decisions/2026-11-27 - D1 Decode to exact text.md`](../decisions/2026-11-27%20-%20D1%20Decode%20to%20exact%20text.md).
- **D2. Licensing.** Decided 2026-11-27: eSpeak NG runs only in the server-side text-to-IPA service; no GPL code ships in a client. See [`decisions/2026-11-27 - D2 Run eSpeak NG server-side.md`](../decisions/2026-11-27%20-%20D2%20Run%20eSpeak%20NG%20server-side.md).
- **D3. Platform.** Decided 2026-11-27: web app and iOS and Android apps from the first release. The Capacitor approach is proposed and awaiting agreement. See [`decisions/2026-11-27 - D3 Web and native apps from the start.md`](../decisions/2026-11-27%20-%20D3%20Web%20and%20native%20apps%20from%20the%20start.md).
- **D4. Kit identity.** Decided 2026-11-27: drum-kit sounds (kicks, snares, toms, hi-hat, cymbals) join the hand percussion in the candidate pool, because M0 found the VCSL bongos and congas too alike to carry data. Final alphabet pending the re-run. See [`decisions/2026-11-27 - D4 Add drum-kit sounds to the stroke pool.md`](../decisions/2026-11-27%20-%20D4%20Add%20drum-kit%20sounds%20to%20the%20stroke%20pool.md).

- **D5. Indian kit samples.** Decided 2026-11-27: volunteer recordings uploaded through the Help
  page, with no commissions. Every upload is made under the Bongolese Contributor Agreement (CC0 1.0
  dedication, contributor promises, moral-rights waiver), which is accepted explicitly and recorded
  per upload by version and hash. See
  [`decisions/2026-11-27 - D5 Volunteer recordings under a CC0 contributor agreement.md`](../decisions/2026-11-27%20-%20D5%20Volunteer%20recordings%20under%20a%20CC0%20contributor%20agreement.md)
  and [`specs/legal/contributor-agreement.v1.md`](../specs/legal/contributor-agreement.v1.md). The
  brief for musicians is
  [`vision/Percussion recording wishlist.md`](../vision/Percussion%20recording%20wishlist.md).

## 9. Build plan

Each milestone ends with something demonstrable and a measured number.

### M0 — Research spikes
- Audition the VCSL percussion samples and confirm their articulations.
- Timeline study: document traditional timelines per language from ethnomusicology sources, draft the codebook rules, and test whether claves stay detectable under data strokes (reserved slots vs overlay).
- Stroke separability experiment: VCSL candidate samples, channel simulator, confusion matrices on real phone and laptop hardware; pick the alphabet. Measure phone-speaker bass limits here.
- G2P bake-off on 10 diverse languages (include a tonal language, a click language, an abjad, and Chinese or Japanese): eSpeak NG vs Epitran vs CharsiuG2P against WikiPron.
- Confirm every **[verify]** item in section 2; settle D1–D4.
- Exit: chosen alphabet with measured confusion under target; G2P stack chosen; decisions recorded.

### M1 — Codec v0 and digital round trip

Status 2026-11-27: codec v1 is built and documented in [`docs/codec.md`](codec.md). The digital round trip is exact for all 21 codebook languages in automated tests. A frozen test corpus and CI remain.

- Write the codec spec: stroke alphabet, IPA figure table, timeline codebook for the first languages, frame format, error correction.
- Implement encode and decode in the codec package; render to WAV offline; decode from WAV.
- Exit: 100% digital loopback on the corpus, in CI.

### M2 — Playable app (web, iOS, Android)

Status 2026-11-27: the web app is live with one kit, and the G2P service is deployed. The iOS and Android shells and the second (Indian percussion) kit remain.

- Compose screen, G2P service with the first languages, iOS and Android shells, sample playback engine, stroke animation, direct IPA input, audio export.
- First musicality pass: accents, swing, rests, two kits (the second is Indian percussion, 4.2).
- Exit: public demo that plays any phrase; first listening test run.

### M3 — Over-the-air decoding
- Capture pipeline (web and native raw-capture plugins), onset detector, preamble sync and calibration, classifier trained on simulated plus recorded channel data, erasure handling.
- Test matrix across devices, distances and noise levels.
- Exit: over-the-air targets in section 7 met on the device matrix.

### M4 — Exact text
- Deterministic phoneme-to-text function, residual coder, fill section; fallback to full-text tail if residual error rates miss target.
- Exit: exact-phrase targets met including case, punctuation, digits and homophones.

### M5 — Breadth and polish
- Expand reviewed languages to 20; expose the rest as beta. Tone as pitch glides for tonal languages. Variable-length code if it improves pace without hurting accuracy.
- Second listening test; code-assignment optimisation for groove.
- Sharing links, PWA install, accessibility review.
- Exit: all section 7 targets met; launch.

### Later
- Learn-to-play mode with notation; decoding a human on real drums; MIDI export; native apps; backing grooves with data-safe arrangement.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Phone speakers and rooms blur strokes more than simulation predicts | Measure on real hardware in M0 before fixing the alphabet; preamble calibration; shrink the alphabet to 12 or 8 strokes with longer figures if needed |
| Browsers refuse to disable microphone processing, especially on mobile | Test per browser in M0; train the classifier on processed audio; native wrapper as fallback (D3) |
| G2P quality is poor outside major languages | Reviewed vs beta tiers; direct IPA input always available; lexicon layer for corrections |
| Spelling residual is brittle | Version pinning in header; full-text tail fallback |
| "Pleasing" conflicts with decodability | Expression confined to non-data dimensions (4.6); listening tests gate releases alongside accuracy |
| Dependency licences (eSpeak NG GPL, CharsiuG2P, PanPhon) | Resolve in M0; server-side isolation. Samples are CC0 (VCSL), so they carry no licence risk |
| VCSL samples are too few or too similar per stroke | Audition in M0; fill gaps from FreePats or project recordings; synthesise extra round-robin variation from existing takes |
| Too few volunteer recordings arrive for a full kit | Circulate the wishlist; accept partial kits; measure each stroke as it arrives |
| The contributor agreement has gaps | It was drafted without legal review: have a lawyer review it, then publish any changes as a new version |
| Temple and ritual percussion used without care | Consult practitioners; credit tabla bols as a drum language in their own right; avoid ritual-specific material |
| Cultural framing of talking-drum traditions | Credit the traditions; consult practitioners before marketing claims |
| A timeline assigned to a language is wrong, sacred, or offensive to its speakers | Source each traditional pattern from published ethnomusicology; avoid liturgical rhythms; consult practitioners; use generated patterns when in doubt |
| Timelines are too alike to tell apart, by ear or by decoder | Minimum-distance rule in the codebook; meter as a first split; voting across cycles; header check value |
| Phrases are far longer than the target: "Hello, world!" takes about 33 s against a 10-word sentence in under 20 s | Replace the full-text fill with the spelling residual (M4); shorten the call and header; tune parity on real-device error rates (M3); favour sparser timelines in the codebook |
| Timeline strokes mask data strokes | Reserved slots (chosen in M0 on simulation); revisit overlay only if M3 hardware results allow |
| The most separable kit is bells and shakers, not bongos and congas | Decision D4: accept the wider kit, record purpose-made drum samples, or mix the two |

## 11. Sources

- eSpeak NG: [Wikipedia](https://en.wikipedia.org/wiki/ESpeak) · [README (Debian mirror)](https://sources.debian.org/src/espeak-ng/1.50%2Bdfsg-7%2Bdeb11u1/README.md) · [ChromeOS WASM port notes](https://chromium.googlesource.com/chromium/src/+/798e59c5275d4131797e8ea2e96e6c6000256b58/docs/accessibility/os/espeak.md)
- Epitran: [GitHub](https://github.com/dmort27/epitran) · [PyPI](https://pypi.org/project/epitran) · [LREC 2018 paper](https://preview.aclanthology.org/fix_video/L18-1429.pdf)
- PanPhon: [COLING 2016 paper](https://preview.aclanthology.org/fix_video/C16-1328.pdf)
- CharsiuG2P: [arXiv 2204.03067](https://arxiv.org/abs/2204.03067) · [community ONNX export](https://huggingface.co/klebster/g2p_multilingual_byT5_small_onnx)
- WikiPron: [GitHub](https://github.com/CUNY-CL/wikipron) · [LREC 2020 paper](https://aclanthology.org/2020.lrec-1.521v2.pdf) · [PyPI](https://pypi.org/project/wikipron)
- PHOIBLE: [phoible.org](https://phoible.org/) · [Zenodo record](https://zenodo.org/records/2626687)
- PolyIPA: [arXiv 2412.09102](https://arxiv.org/abs/2412.09102)
- ggwave: [README](https://cdn.jsdelivr.net/gh/ggerganov/ggwave@master/README.md) · [npm](https://npmjs.com/package/ggwave)
- Stroke recognition: [tabla strokes, feed-forward network](https://dx.doi.org/10.1007/978-81-322-2734-2_35) · [tabla four-way classification, arXiv 2104.09064](https://arxiv.org/pdf/2104.09064.pdf) · [Carnatic drum transcription, arXiv 2211.15185](https://arxiv.org/pdf/2211.15185) · [hand-drum real-time classification, NIME 2015](https://zenodo.org/records/1179112/files/nime2015_147.pdf)
- Drum languages: [dùndún acoustic study, Frontiers 2021](https://www.frontiersin.org/articles/10.3389/fcomm.2021.652542) · [dùndún and bàtá, Frontiers](https://www.frontiersin.org/articles/10.3389/fcomm.2021.652690/text) · [Smithsonian summary](https://www.smithsonianmag.com/smart-news/how-west-african-drums-really-talk-180978296/)
- Timelines: [Bell pattern (Wikipedia)](https://en.wikipedia.org/wiki/Bell_pattern) · [Clave (Wikipedia)](https://en.wikipedia.org/wiki/Clave_(rhythm)) · [Toussaint, "The Euclidean algorithm generates traditional musical rhythms"](https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf) · [Euclidean rhythm (Wikipedia)](https://en.wikipedia.org/wiki/Euclidean_rhythm) · [The Distance Geometry of Music](https://ar5iv.labs.arxiv.org/html/0705.4085) · [Agawu on the standard pattern](https://music.arts.uci.edu/abauer/6.2/readings/Agawu_JAMS_06.pdf) · [Smithsonian Folkways on bell patterns](https://folkways.si.edu/braiding-rhythms-the-role-of-bell-patterns-in-west-african-and-afro-caribbean-music/tools-for-teaching/smithsonian)
- Indian percussion: [Mridangam Stroke Dataset (Zenodo)](https://zenodo.org/records/1265188) · [Corpora for Music Information Research in Indian Art Music](http://www.icmc14-smc14.net/images/proceedings/OS6-B07-CorporaforMusic.pdf) · [Freesound: Ghatam-Morsing-Improvisation (CC0)](https://freesound.org/people/ajaysm/sounds/176273/) · [Splice: South Indian Percussion](https://splice.com/sounds/packs/aaroh/south-indian-percussion/samples) · [Distant Rhythms India](https://earthmoments.com/products/distant-rhythms)
- Samples: [VCSL on GitHub](https://github.com/sgossner/VCSL) · [VCSL at Versilian Studios](https://versilian-studios.com/vcsl/) · [FreePats World and Rare Percussion](https://freepats.zenvoid.org/Percussion/world-and-rare-percussion.html)
- Browser audio: [MDN media constraints](https://developer.mozilla.org/en-US/docs/Web/API/Media_Streams_API/Constraints) · [getUserMedia audio constraints (addpipe)](https://blog.addpipe.com/audio-constraints-getusermedia/) · [Chrome AudioWorklet design pattern](https://developer.chrome.com/blog/audio-worklet-design-pattern) · [MDN AudioWorklet](https://developer.mozilla.org/docs/Web/API/Web_Audio_API/Using_AudioWorklet) · [Web-Onset](https://github.com/Keavon/Web-Onset)
