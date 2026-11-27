# Bongolese codec v1

How a phrase becomes strokes and back, as implemented in
[`frontend/web/src/codec/`](../frontend/web/src/codec/) and
[`frontend/web/src/audio/`](../frontend/web/src/audio/). If either changes, this file changes in the
same commit.

## Contracts it reads

| File | What it fixes |
|---|---|
| [`specs/codec/symbols.v0.json`](../specs/codec/symbols.v0.json) | IPA symbol → byte table (178 symbols, escape, aliases) |
| [`specs/timelines/codebook.v0.json`](../specs/timelines/codebook.v0.json) | Language → meter and clave pattern |
| [`frontend/web/public/kit/v0/kit.json`](../frontend/web/public/kit/v0/kit.json) | The 16 data strokes, their order, and the claves |

## Strokes and bytes

- **One byte is two strokes.** The 16 data strokes give 4 bits each, so a byte is its high nibble
  then its low nibble.
- **The symbol table is laid out so the first stroke follows manner of articulation:**
  - 0x1_ plosives, played on the rimshot
  - 0x2_ nasals, on the tom rim
  - 0x4_ and 0x5_ fricatives, on the hi-hat and small shaker
  - 0x9_ to 0xC_ vowels, on the cymbal bell and agogo bells
  - 0xD_ and 0xE_ diacritics, on the cowbells
  - 0xF_ stress, length and tone, on the woodblock

  The second stroke follows place of articulation, or backness for vowels.
- **Byte 0x00 in the body is a word boundary** and is played as two rests.
- **Byte 0xFF is an escape** followed by three bytes holding any Unicode code point, so IPA outside
  the table still round-trips.
- **Normalisation:** input is NFC-normalised. Whitespace collapses to one boundary, and aliases
  apply (`g` → `ɡ`, `ʧ` → `t͡ʃ`, `:` → `ː`). A precomposed character missing from the table is
  decomposed if all its parts are in it.

## Frame

In playing order:

| Part | Content | Strokes |
|---|---|---|
| Count-in | One cycle of the timeline alone | 0 data |
| Call | Strokes 0–15 in order; marks the start and calibrates the decoder | 16 |
| Header | `version, flags, language check (CRC-8 of the language id), body length, fill length` + Reed–Solomon parity 4 | 18 |
| Payload | `body ‖ fill ‖ CRC-16(header ‖ body ‖ fill)`, split into blocks of ≤ 191 bytes, each with Reed–Solomon parity `min(64, max(6, 2·⌈n/6⌉))` | 2 per byte |
| End | One cycle of the timeline alone | 0 data |

- **Fill (D1, exact text):** the fill holds the full UTF-8 text when "Send exact text" is on. This
  is the PRD's fallback form of the exact-text layer. The spelling-residual form, which is much
  shorter, is M4.
- **Error correction:** Reed–Solomon is over GF(2⁸) with primitive 0x11d, so a block corrects
  `2·errors + erasures ≤ parity`.
- **Safety:** the decoder shows nothing unless the CRC-16 matches and the language check agrees
  with the rhythm.

## Timeline

- **Clave slots:** the language's pattern repeats for the whole phrase. Its pulses are reserved for
  the claves.
- **Data slots:** data strokes fill the other pulses in order. A slot with no data left is a rest.
- **Language identification:** the decoder scores every codebook pattern against where it heard
  claves, adds how well the call matches, and takes the best. The header's language check must
  then agree.

## Playback

- **Pulse:** a sixteenth note, so `60 / BPM / 4` seconds, with tempo 90–130 BPM.
- **Expression, which carries no data:**
  - swing on odd pulses, up to 12%
  - ±4 ms humanisation
  - velocity variation
  - an accent on the stroke after primary stress
  - a louder clave downbeat
  - round-robin choice among a stroke's takes
- **Output:** playback uses Web Audio. WAV export mixes the same events offline with a soft limiter.

## Decoding audio

1. **Detect hits:** resample to 44.1 kHz, then detect onsets by log-mel spectral flux.
2. **First-pass labels:** label each hit against kit templates. A feature is 12 log-mel frames of
   the energy the hit adds over what was already sounding, so a ringing previous stroke does not
   mask the new one.
3. **Find the tempo:** take the largest period whose multiples explain the gaps between hits. This
   is robust to swing and to double hits.
4. **Fit the grid:** try several phrase starts. For each, track the grid hit by hit with a running
   least-squares fit, then estimate swing from odd and even slot residuals.
5. **Read slots:** classify each occupied slot from features taken at the slot's grid time, ±4 ms.
   Hits are only used to say which slots are occupied, because detection latency varies with
   masking.
6. **Calibrate:** add the call's 16 slots, and the count-in claves, as templates. Then re-read
   every slot and decode the frame.

## Measured

Automated tests, `npm test` in `frontend/web/`:

- **Digital round trip:** every codebook language decodes exactly at the 12% swing limit, at tempos
  from 90 to 130 BPM. This includes exact text in Latin, Arabic and Japanese script, and
  escape-coded IPA.
- **Noise:** a 48 kHz copy with noise at 25 dB SNR also decodes.
- **Speed:** decoding takes about 0.5 s per phrase.

Over-the-air decoding is untested on real devices. The template matcher is far weaker than the
trained classifier M3 plans (M0 measured templates alone at 45–48% through a simulated channel).

## Known limits

- **Long phrases.** "Hello, world!" with exact text takes about 33 s at 112 BPM. The causes are the
  full-text fill, the 16-stroke call and 18-stroke header, about 33% parity, and dense timelines:
  English reserves 7 of 16 pulses for the claves. The PRD target is a 10-word sentence in under
  20 s.
- **Phrase size.** The body and fill are each limited to 255 bytes.
