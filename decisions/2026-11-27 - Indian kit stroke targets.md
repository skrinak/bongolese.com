# Indian kit stroke targets

> **Status:** Proposed

Agreed by the project owner on 2026-11-27 ("use what works, add the rest to decisions"). Proposed
until the Indian kit (PRD 4.2, decision D5) is recorded and measured.

## Context

The M0 separability method was run on the CompMusic Mridangam Stroke Dataset: 7,143 recordings, one
player, six tunings, through a simulated phone speaker, room and microphone. Evidence:
`decisions/evals/2026-11-27-mridangam-separability.md`; code: `utils/strokelab/strokelab/mridangam.py`.

- **Mridangam alone:** at most 3 strokes stayed under 1% pairwise confusion at 20 dB SNR (dheem,
  num and ta, tuning C). The 10 strokes together scored 79%.
- **Second tuning:** treating each tuning as its own class added almost nothing: 3 classes, from
  2 strokes.
- **Combined with the current 16-stroke kit:** only ta joined the best 16 and the largest
  under-1% set (15).
- **Licence:** the dataset is CC BY-NC, so none of its audio can ship in the app. It informs which
  strokes to record, and that is all it is used for.

## Decision

The Indian kit is recorded across many instruments, and the session prioritises strokes whose
character is in the attack.

**Strokes that worked, so they are recording targets:**

| Stroke | Why |
|---|---|
| Mridangam **num** | Under 3% of its energy below 300 Hz; 88–92% accurate, even through an 800 Hz speaker high-pass |
| Mridangam **ta** and **tha** | Treble strokes, 88–96% |
| Mridangam **cha** (chapu) | Borderline; record it and measure again |

**The same reasoning extends to instruments not yet tested:** tabla dayan bols (na/ta, tin, te,
tit), ghatam, kanjira slaps, thavil and chenda sticks, manjira, and the treble strokes of
pakhawaj, dholak and khol.

## Kept for future reference: strokes that did not work

| Stroke | Problem |
|---|---|
| Mridangam **thom**, **tham**, **dheem** | Bass strokes with 95–97% of their energy below 500 Hz, where phone speakers are weakest. They confuse with one another (tham → thom 27%), lose most at 10 dB (dheem 57%), and probably ring into the next stroke at 125 ms spacing |
| Mridangam **thi** | Near-duplicate of ta for the classifier (12–17% confusion each way) |
| Mridangam **bheem** | Too few recordings at most tunings to judge |
| By extension: tabla bayan (ge/ghe), pakhawaj and mridangam bass heads, gumki slides, dhol bass, morsing sustain | Same low-frequency and sustain problems as the kick drum in the first kit (D4) |

Revisit these strokes if any of the following holds:

- Playback moves to devices with real bass: headphones, a line-out mode, or external speakers
  detected by the native apps.
- The M3 classifier, trained on real device recordings, separates them where template matching
  could not.
- They are used for expression only (accents, fills) and carry no data.
- A different stroke spacing is chosen.

## Alternatives considered

- **Ship the viable CC BY-NC strokes now.** Rejected: the licence forbids commercial use, and
  Bongolese is not declared non-commercial.
- **A mridangam-only kit.** Rejected: 3 separable strokes is far short of 16.

## Consequences

- The recording brief and the Help page's contribution list ask for treble, attack-led strokes
  first. Bass strokes are welcome but marked as lower priority.
- The Indian kit will be a multi-instrument kit, like the first one.
- Every recorded stroke is measured with the same method before it joins the kit, including the
  ones predicted to work.
- **Caveats:** one player, one drum, and a simulated channel only. Short recordings understate
  sustain.
