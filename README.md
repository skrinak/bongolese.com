# Bongolese

**Text you can drum.** Bongolese turns any typed phrase into a groove played on drum-kit sounds and
percussion, and turns a recording of that groove back into the original text. It works through the
International Phonetic Alphabet (IPA), so it is meant to work in every language whose sounds IPA can
write down. It runs on the web and on iOS and Android phones, and it is designed to sound like a
drummer playing, not like a modem.

> **Status: first app live.** Try it at https://bongolese.com. It encodes
> text (15 languages) or IPA into a groove, plays it, exports WAV and decodes it back to the exact
> text from an audio file. Over-the-air decoding, real-device testing and the mobile wrappers
> remain. The plan is [`docs/PRD.md`](docs/PRD.md); the
> codec as built is [`docs/codec.md`](docs/codec.md).

## What it will do

1. You type a phrase and pick a language, in a browser or in the iOS or Android app.
2. The app converts the text to IPA phonemes.
3. Each phoneme becomes a short figure of two strokes, drawn from a kit of 16 sounds (see below).
4. The phrase plays back as a groove, with the notation and IPA shown as it sounds.
5. Another device, often a phone, records it through its microphone and decodes it to the text you
   typed.

## The kit

The kit mixes drum-kit sounds with percussion. Every sound had to earn its place by staying
distinguishable after passing through a simulated phone speaker, a room and a microphone.

| Family | Sounds in the provisional kit |
|---|---|
| Drum kit | snare hit, snare rimshot, low-tom rim, choked hi-hat, choked cymbal bell, choked cymbal stick |
| Bells | three agogo bells, two cowbells |
| Percussion | cajón, cabasa, large and small shakers, woodblock |
| Timeline | claves, reserved for the language's rhythm and never used for data |

- **No kick drum or tom heads.** Their energy sits below 300 Hz, which phone speakers barely play.
  The kit keeps the drum sounds whose character is in the attack.
- **Choked cymbals and hi-hat.** A ringing cymbal would mask the next stroke, which arrives 125 ms
  later, so these are cut short.
- **Measured, not yet heard on devices.** In simulation the kit scores 99.6% per stroke at 20 dB
  signal-to-noise. It is provisional until it has been auditioned and tested on real phones and
  laptops.
- **Free to ship.** All sounds come from the Versilian Community Sample Library, which is public
  domain (CC0).

### A second kit: Indian percussion (planned)

The next kit draws on Indian percussion:

- tabla, played across its range of bols
- pakhawaj and mridangam
- ghatam, kanjira and morsing
- folk, temple and festive drums such as dhol, dholak, thavil, chenda, nagara, khol and manjira

It fills the same 16 roles, so every phrase decodes the same way whichever kit plays it. The
decoder recognises the kit from the opening call.

The 16 strokes will be chosen by the same separability test as the first kit. A test on mridangam
recordings confirmed that sharp treble strokes survive phone speakers and deep bass strokes don't.

No open sample set covers these instruments. They will come from volunteer musicians (decision
D5, no commissions), and every upload is made under the
[Bongolese Contributor Agreement](specs/legal/contributor-agreement.v1.md), which dedicates it to
the public domain under CC0 1.0. The
prioritised list of instruments and strokes, with recording guidelines for musicians, is
[`vision/Percussion recording wishlist.md`](vision/Percussion%20recording%20wishlist.md). Recordings can be uploaded on the app's Help page. Tabla bols
are themselves a spoken drum language, and several of these instruments have temple and ritual
uses, so the work will be done with practitioners and credited.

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

**In scope for the first release:** a web app and iOS and Android apps that encode typed text or
direct IPA, play it, and decode it from the microphone or an audio file; at least two kits that decode identically; a distinct
meter and clave pattern for each supported language; audio export and shareable links.

**Not in scope for the first release:** decoding a person playing real drums, long documents,
and secrecy (this is an encoding, not encryption).

## Architecture

| Part | What it is | State |
|---|---|---|
| Client | TypeScript, React and MUI v9, installable as a PWA, in [`frontend/web/`](frontend/web/) | Live at https://bongolese.com |
| Codec | Pure TypeScript: IPA symbol table, frame, Reed–Solomon, language timelines; documented in [`docs/codec.md`](docs/codec.md) | Built; exact digital round trip for all 21 languages |
| Audio | Web Audio playback; microphone capture, onset detection and stroke classification on the device | Built; over-the-air accuracy untested |
| Text-to-IPA service | Deterministic Python Lambda (eSpeak NG, Epitran) behind API Gateway, in [`backend/lambda/g2p/`](backend/lambda/g2p/), deployed by CDK from [`backend/infrastructure/`](backend/infrastructure/). eSpeak NG's GPL licence stays on the server | Deployed in us-east-1, 15 languages |
| Mobile apps | The same client wrapped for iOS and Android (Capacitor proposed), with a native plugin per platform that captures the microphone without voice processing, and an offline English lexicon | Not started |
| Contributions | Help-page uploads go straight to a private S3 bucket through presigned posts, after a small Lambda checks the details and the contributor's acceptance of the agreement (version and fingerprint recorded); each upload emails the maintainer | Live |
| Hosting | Private S3 bucket behind a dedicated CloudFront distribution, with an HTTPS certificate and Route 53 DNS for `bongolese.com` (`www` redirects to the bare domain), all from stack `BongoleseWeb` | Live |

Bongolese has no agent or LLM loop: every step is computed, not generated. Microphone audio never
leaves the device.

## Roadmap

| Milestone | Delivers | State |
|---|---|---|
| M0 Research spikes | Kit chosen, text-to-IPA engines compared, timeline codebook drafted, decisions made | Done in simulation; real-device tests remain |
| M1 Codec | Written spec and a perfect file-based round trip | Round trip exact for all languages; spec in `docs/codec.md` |
| M2 App | Type a phrase and hear it, on the web, iOS and Android, with two kits | Web app live; mobile apps and the second kit remain |
| M3 Over the air | Decoding from speaker to microphone | Not started |
| M4 Exact text | Spelling, case, punctuation and digits recovered in a short fill | Working with the long full-text fill; the short form remains |
| M5 Breadth and polish | 20 reviewed languages, tonal languages, launch | Not started |

Targets and risks are in [`docs/PRD.md`](docs/PRD.md). Current work is tracked in
[`tasks.md`](tasks.md).

## Decisions made

| Decision | Outcome |
|---|---|
| D1 Accuracy | Decoding returns the exact text typed, including spelling, capitals, punctuation and digits |
| D2 Licensing | eSpeak NG runs only on the server, so no GPL code ships in the apps |
| D3 Platform | Web plus iOS and Android apps from the first release |
| D4 Kit | Drum-kit sounds join the percussion pool; the kit above is the most separable 16 |
| Component library | MUI v9 for the client |
| Offline English | A CMUdict-based English lexicon in the client, for the phone apps (proposed, starts with iOS work) |
| D5 Indian kit samples | Volunteer recordings uploaded through the app, no commissions, under a CC0 contributor agreement accepted explicitly per upload |

Each has a record in [`decisions/`](decisions/).

## Getting started

You need Node 20+, and for typed text `uv` and `espeak-ng` (`brew install espeak-ng`).

```bash
cd frontend/web
npm install
npm run dev        # http://localhost:5173
```

- **Compose** turns text (15 languages) or IPA (any language) into a groove. Play it, download a
  WAV, or press *Decode it*.
- **Listen** decodes a recording, an audio file (WAV, FLAC, MP3, M4A and others), or the phrase you
  just composed, and plays back whatever it decoded.
- **Kit** plays every stroke, for auditioning the kit.
- **Help** explains everything, and has a form for contributing drum samples to grow the
  vocabulary.

To render a phrase from the command line, with a check that it decodes back to the exact text:

```bash
cd frontend/web
npm run render-phrase -- --text "Shall I compare thee to a summer’s day?" --language eng --out sonnet.wav
npm run render-phrase -- --verify sonnet.wav
```

A sample recording made this way, the first line of Shakespeare's Sonnet 18, is in
[`docs/media/`](docs/media/) with its notation, ready for Wikimedia Commons. It illustrates the
draft Wikipedia article, [`docs/Bongolese (Wikipedia draft).wiki`](docs/Bongolese%20(Wikipedia%20draft).wiki).

Tests and checks:

```bash
cd frontend/web && npm test && npm run lint && npm run typecheck
cd backend/lambda/g2p && uv run pytest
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
