# D1 — Decode to exact text

> **Status:** Proposed

Chosen by the project owner on 2026-11-27. Not yet executed: the codec does not exist. This record
moves to `Shipped` when M4 meets its exact-text targets.

## Context

IPA records sounds, not spelling. A phrase decoded from phonemes alone loses spelling choices
(*there*, *their*, *they're*), capitals, punctuation and digits, and the best published multilingual
phoneme-to-text model still got roughly 3–5% of characters wrong. `docs/PRD.md` section 4.4 set out
three options: phonemes only with a model guessing the spelling, raw UTF-8 bytes, or phonemes plus a
spelling residual.

## Decision

A decoded phrase had to equal the typed text exactly, including spelling, capitals, punctuation and
digits. The PRD's option C was adopted: phonemes in the body of the phrase, then a short closing fill
carrying only the corrections that a deterministic phoneme-to-text function, shared by encoder and
decoder, would otherwise get wrong. The fill sat behind the same error correction and checksum as
the body.

## Alternatives considered

- **Phonemes with best-guess spelling.** Shorter phrases and no M4, but some decoded text would be
  wrong in ways the user could not detect. Rejected.
- **Raw UTF-8 bytes.** Exact, but IPA would play no part and every language would sound alike.
  Rejected in the PRD.

## Consequences

- M4 (exact text) stayed in the build plan.
- Every phrase grew by the length of its fill: near zero for languages with regular spelling, longer
  for English.
- Encoder and decoder had to pin the same phoneme-to-text version, carried in the header.
- If the residual proved too brittle in M4, the fallback was to send the full text in the fill,
  roughly doubling phrase length.
