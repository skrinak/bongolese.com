# D4 — Add drum-kit sounds to the stroke pool

> **Status:** In-progress

Chosen by the project owner on 2026-11-27. Being executed: the separability experiment is re-running
with drum-kit candidates. This record moves to `Shipped` when the final alphabet is chosen.

## Context

M0 spike S2 found that the VCSL bongo and conga samples were mutually confusable after a simulated
phone speaker, room and microphone. No bongo or conga made the most separable stroke set, and a
drums-only kit kept just 3 strokes under 1% pairwise confusion. The best 13–16 strokes were agogo
bells, cowbells, shakers, darbuka, tambourine, clap and woodblock. Evidence:
`decisions/evals/2026-11-27-stroke-separability.md`.

## Decision

Drum-kit sounds were added to the candidate pool alongside the hand percussion: VCSL's bass drums,
snares, toms, hi-hat and cymbals. The data alphabet is the most separable set from the combined
pool, measured the same way as S2.

## Alternatives considered

- **Record purpose-made bongo and conga samples.** It would have kept a hand-drum identity, at
  the cost of a recording session. Not chosen.
- **Accept the measured hand-percussion set as it was.** Fastest, but it was mostly bells and
  shakers.
- **Force a few VCSL hand drums into the alphabet.** Lower accuracy on those strokes.

## Consequences

- The kit's character moved from hand percussion towards a full drum kit plus percussion. The
  product description ("hand percussion") needs revisiting once the alphabet is chosen.
- Kick drums and low toms put their energy where phone speakers are weakest. Their usefulness
  depends on the attack transient, which the re-run measures.
- Cymbals ring longer than the 125 ms stroke spacing and may need to be choked or truncated.

## Result

Evidence: `decisions/evals/2026-11-27-stroke-separability-kit.md` (87 candidates, simulated channel).

- **Masking sounds:** both suspended cymbals, the open and loose hi-hat, the concert bass drum,
  the rope snares and the low tom were still within 12 dB of their peak 125 ms after the hit.
  They entered the pool as choked versions (the first 120 ms, with a 30 ms fade).
- **Larger alphabet:** the largest set with every pairwise confusion under 1% grew to 24 strokes.
  This run fed only alphabet strokes, not rolls, into the preceding-stroke tail, so part of the
  gain over the first run's 13 came from that change of method rather than from the kit.
- **Kick drums and toms:** they carry 90–100% of their energy below 300 Hz. The VCSL kick scored
  about 64% at either speaker roll-off, and no tom head made any selected set, because toms
  confused with each other and with the congas. The kit sounds that did survive were attack
  sounds: snare hits and rimshot, cross-stick, choked cymbal bell and stick, choked hi-hat, and
  low-tom rim.
- **Codec constraint:** two-stroke figures need at least 13 strokes (169 figures) to cover the
  roughly 155 IPA symbols plus control symbols. The 12- and 8-stroke sets were therefore too small
  for the fixed-length code.

| Set | Kit sounds | air20, held-out takes | air10, held-out takes | Worst pair, air20 |
|---|---|---|---|---|
| Unconstrained 16 | 6 | 99.6% | 98.8% | 1.0% |
| Kit-led 16 (kick, snare, hi-hat forced in) | 7 | 98.7% | 96.8% | 3.0% |

**Provisional alphabet for M1: the unconstrained 16.**

- Members: agogo high, agogo low and legacy agogo 3; cabasa rub; cajón hit; cowbell double and
  muted; choked cymbal bell and choked cymbal stick; choked loose hi-hat; large shaker; small
  shaker; snare hit; snare rimshot; low-tom rim; woodblock.
- Pending the owner's audition and the hardware channel test.
- The cabasa rub was a gesture the kit run excluded elsewhere and is the first candidate to
  replace if it sounds wrong.
- The kit-led set has a recognisable kick, snare and hi-hat core, at 0.9 points of accuracy and
  a 3% worst-pair confusion. It remains the alternative if the owner wants a clearer drum-kit
  sound.
