# Bongolese

**Text you can drum.** Bongolese turns any typed phrase into hand percussion and turns a recording of
that percussion back into the original text. It works through the International Phonetic Alphabet
(IPA), so it is meant to work in every language whose sounds IPA can write down, and it is designed
to sound like a percussionist playing, not like a modem.

> **Status: planning.** Nothing is built yet. This repository holds the plan, the research behind it
> and the scaffold the code will land in. The full plan is [`docs/PRD.md`](docs/PRD.md).

## What it will do

1. You type a phrase and pick a language.
2. The app converts the text to IPA phonemes.
3. Each phoneme becomes a short figure of hand-drum strokes, drawn from a kit of about 16 strokes
   (bongos, congas and a few colour sounds).
4. The phrase plays back as a groove, with the notation and IPA shown as it sounds.
5. Another device records it through its microphone and decodes it to the text you typed.

## What the project is trying to achieve

Three goals, in priority order. They pull against each other, and the design work is mostly about
where each one wins.

| Goal | What it means |
|---|---|
| **Round-trip accuracy** | What is decoded equals what was typed, including spelling, capitals, punctuation and digits. A failed decode is reported as a failure, never shown as a confident wrong answer. |
| **Language breadth** | Typed text works for every language we can convert to IPA automatically (roughly 100 with today's open tools). Direct IPA input covers the rest. |
| **Musicality** | The text is carried by which stroke lands on which beat, and the language by the rhythm it is played in. Velocity, swing and sample variation stay free for expression. Releases are gated on listening tests as well as accuracy. |

## How it works

```
ENCODE  text ──▶ IPA ──▶ stroke figures ──▶ arranged groove ──▶ audio
DECODE  audio ──▶ onsets ──▶ stroke classes ──▶ error correction ──▶ IPA ──▶ text
```

- **A compositional code.** Languages use thousands of distinct IPA segments, far more than any
  listener or classifier can tell apart as drum sounds. Each IPA letter is therefore a two-stroke
  figure, and diacritics are follow-on figures.
- **Similar sounds get similar figures.** The mapping follows how sounds are made in the mouth:
  manner picks the stroke type, place of articulation picks the pitch, voicing picks muted or
  ringing.
- **Exact text needs more than phonemes.** IPA drops spelling (*there* and *their* sound the same).
  The phrase ends with a short fill that carries only the spelling corrections, behind error
  correction and a checksum.
- **Timing tells you the language.** Each language plays over its own clave pattern and meter, the way
  a timeline organises West African and Afro-Cuban music. You can hear which language is playing
  before any phoneme is decoded.
- **A call-and-response frame.** Every phrase opens with a fixed riff that plays each stroke once.
  It marks the start and lets the decoder calibrate to the speaker and room.

## Scope

**In scope for the first release:** a web app that encodes typed text or direct IPA, plays it, and
decodes it from the microphone or an audio file; at least two kits that decode identically; a distinct
meter and clave pattern for each supported language; audio export and shareable links.

**Not in scope for the first release:** decoding a person playing real drums, long documents,
secrecy (this is an encoding, not encryption), and native mobile apps.

## Planned architecture

| Part | Plan |
|---|---|
| Client | TypeScript, React and MUI v9, installable as a PWA, in [`frontend/web/`](frontend/web/) |
| Codec | A pure TypeScript package with a written spec and test vectors |
| Audio | Web Audio for playback; microphone capture, onset detection and a small stroke classifier run on the device |
| Text-to-IPA service | Deterministic Python on AWS Lambda behind API Gateway, in [`backend/lambda/`](backend/lambda/) |

Bongolese has no agent or LLM loop: every step is computed, not generated. Microphone audio never
leaves the device.

## Roadmap

| Milestone | Delivers |
|---|---|
| M0 Research spikes | Stroke set chosen by measurement on real phones and laptops; text-to-IPA tools compared; open decisions settled |
| M1 Codec | Written spec and a perfect file-based round trip |
| M2 Web app | Type a phrase and hear it |
| M3 Over the air | Decoding from speaker to microphone |
| M4 Exact text | Spelling, case, punctuation and digits recovered |
| M5 Breadth and polish | 20 reviewed languages, tonal languages, launch |

Targets, risks and the four decisions still open are in [`docs/PRD.md`](docs/PRD.md). Current work
is tracked in [`tasks.md`](tasks.md).

## Getting started

There is no application to run yet. The repository guard works today:

```bash
make check-links
```

## How this repository is organized

Every directory has a README stating what belongs in it. Read the one next to the file you are about
to create. The rules are in [`CLAUDE.md`](CLAUDE.md).

## Acknowledgements

- Drum speech is not a new idea. The Yorùbá dùndún carries the tones of speech and the bàtá drums
  use strokes as a code for Yorùbá. Bongolese borrows from both traditions and claims neither.
- The repository structure comes from the [groundwork](https://github.com/skrinak/groundwork)
  scaffold.

## Licence

No licence has been chosen yet. Until one is added, all rights are reserved.
