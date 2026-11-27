# Scorecard — stroke separability and clave coexistence (simulated channel)

> **Generated artifact** — produced by `uv run --project utils/strokelab python -m strokelab.experiment --kit` on 2026-11-27. Written once, never
> hand-edited; re-running writes a new dated file.

Run time 11.4 min · seed 20261127 · full run · 489 VCSL files · 87 candidate data strokes · claves held out for the timeline.

## Method

- Each test sound comes from a VCSL take the model never trained on (two folds split by take; near-identical takes kept together).
- Every example is rendered at the operating rate: a previous stroke 125 ms ±15 ms earlier (85% of examples), random velocity, ±2 ms onset-estimate jitter.
- Channel: resonant speaker high-pass (300, 500 or 800 Hz ±10%), low-pass 8–12 kHz, soft clipping; synthetic room (RT60 0.2–0.8 s, DRR 0–12 dB); pink or babble noise; mic high-pass 80–150 Hz; random gain; 16-bit; 30% of examples through Opus 16/24 kbps or AAC 32/48 kbps (all of them in `air20-codec`).
- Features: 40-band log-mel, 50, 100 ms windows from 5 ms before the onset, gain-normalised.
- Training: 150 renders per stroke per fold under a mixed channel; testing: 100 per stroke per fold per condition.

## Model comparison (all candidates)

| Model | Window | digital | air30 | air20 | air10 | air20-codec | air20-hp300 | air20-hp800 |
|---|---|---|---|---|---|---|---|---|
| logreg | 50 ms | 0.742 | 0.727 | 0.721 | 0.682 | 0.698 | 0.733 | 0.721 |
| logreg | 100 ms | 0.769 | 0.760 | 0.760 | 0.722 | 0.745 | 0.767 | 0.752 |
| mlp | 50 ms | 0.744 | 0.718 | 0.715 | 0.682 | 0.693 | 0.729 | 0.711 |
| mlp | 100 ms | 0.772 | 0.746 | 0.749 | 0.713 | 0.734 | 0.761 | 0.742 |

Nearest-template baseline (one calibration render per stroke per session, same channel; 100 ms window): digital 0.491, air20 0.487, air10 0.467.

Chosen model for selection: **logreg@100**.

## Selected stroke sets

Selection condition `air20` (20 dB SNR, mixed speakers and rooms, 30% codec). Largest set with every pairwise confusion under 1% (restricted-posterior estimate): **24 strokes**.

### 16 strokes

Members: `agogo:Agogo_High`, `agogo:Agogo_Low`, `agogo:agogoBell3:legacy`, `cabasa:Cabasa1_Rub`, `cajon:Cajon_hit1`, `cowbell:Cowbell2_Double`, `cowbell:Cowbell2_Muted`, `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `snare:Snare4_rimshot`, `tom:TomL_rimS`, `woodblock:wood_click`

Kit sounds in the set: 6.

Median share of energy below 400 Hz across members: 0.00. Members with more than half their energy below 400 Hz: 2.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.9963 | 0.0150 | snare:Snare2_HitSN → cajon:Cajon_hit1 0.015; tom:TomL_rimS → cajon:Cajon_hit1 0.015; cajon:Cajon_hit1 → snare:Snare4_rimshot 0.010 | 0.9978 | 0.0150 | 3200 |
| air30 | 0.9944 | 0.0100 | agogo:Agogo_Low → cymbal:susCymb1_hit_bell:choked 0.010; cowbell:Cowbell2_Muted → tom:TomL_rimS 0.010; cabasa:Cabasa1_Rub → cymbal:susCymb1_hit_stick:choked 0.005 | 0.9966 | 0.0100 | 3200 |
| air20 | 0.9963 | 0.0100 | agogo:Agogo_Low → tom:TomL_rimS 0.010; agogo:Agogo_High → snare:Snare4_rimshot 0.010; cajon:Cajon_hit1 → snare:Snare2_HitSN 0.005 | 0.9969 | 0.0100 | 3200 |
| air10 | 0.9884 | 0.0250 | cowbell:Cowbell2_Muted → tom:TomL_rimS 0.025; agogo:Agogo_Low → tom:TomL_rimS 0.020; woodblock:wood_click → snare:Snare4_rimshot 0.015 | 0.9966 | 0.0100 | 3200 |
| air20-codec | 0.9928 | 0.0150 | agogo:Agogo_Low → cowbell:Cowbell2_Muted 0.015; agogo:agogoBell3:legacy → tom:TomL_rimS 0.010; shakerS:ShakerLowFaster_Down → cajon:Cajon_hit1 0.010 | 0.9978 | 0.0050 | 3200 |
| air20-hp300 | 0.9941 | 0.0200 | cabasa:Cabasa1_Rub → snare:Snare2_HitSN 0.020; agogo:Agogo_Low → cowbell:Cowbell2_Muted 0.010; snare:Snare2_HitSN → cajon:Cajon_hit1 0.010 | 0.9972 | 0.0100 | 3200 |
| air20-hp800 | 0.9956 | 0.0150 | agogo:agogoBell3:legacy → tom:TomL_rimS 0.015; cajon:Cajon_hit1 → agogo:Agogo_Low 0.005; cymbal:susCymb1_hit_stick:choked → shakerL:LShaker_Shake1D 0.005 | 0.9978 | 0.0050 | 3200 |

### 12 strokes

Members: `agogo:Agogo_High`, `agogo:agogoBell2:legacy`, `cajon:Cajon_hit1`, `cowbell:Cowbell2_Double`, `cymbal:susCymb1_hit_stick:choked`, `darbuka:Darbuka_2_hit`, `hihat:HiHat_HitLoose:choked`, `shakerS:ShakerLowFaster_Down`, `shakerS:ShakerLowFaster_Up`, `snare:Snare3M_HitSN`, `snare:Snare4_rimshot`, `tom:TomL_rimS`

Kit sounds in the set: 5.

Median share of energy below 400 Hz across members: 0.05. Members with more than half their energy below 400 Hz: 2.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.9950 | 0.0150 | snare:Snare4_rimshot → snare:Snare3M_HitSN 0.015; darbuka:Darbuka_2_hit → cajon:Cajon_hit1 0.010; cajon:Cajon_hit1 → snare:Snare3M_HitSN 0.005 | 0.9967 | 0.0350 | 2400 |
| air30 | 0.9929 | 0.0150 | snare:Snare4_rimshot → snare:Snare3M_HitSN 0.015; shakerS:ShakerLowFaster_Up → cajon:Cajon_hit1 0.010; darbuka:Darbuka_2_hit → cajon:Cajon_hit1 0.010 | 0.9967 | 0.0100 | 2400 |
| air20 | 0.9908 | 0.0150 | tom:TomL_rimS → snare:Snare4_rimshot 0.015; darbuka:Darbuka_2_hit → cajon:Cajon_hit1 0.010; snare:Snare4_rimshot → snare:Snare3M_HitSN 0.010 | 0.9958 | 0.0100 | 2400 |
| air10 | 0.9900 | 0.0150 | shakerS:ShakerLowFaster_Down → snare:Snare3M_HitSN 0.015; snare:Snare4_rimshot → snare:Snare3M_HitSN 0.010; snare:Snare3M_HitSN → snare:Snare4_rimshot 0.010 | 0.9954 | 0.0050 | 2400 |
| air20-codec | 0.9892 | 0.0200 | shakerS:ShakerLowFaster_Up → cajon:Cajon_hit1 0.020; snare:Snare4_rimshot → snare:Snare3M_HitSN 0.015; cymbal:susCymb1_hit_stick:choked → snare:Snare3M_HitSN 0.010 | 0.9950 | 0.0250 | 2400 |
| air20-hp300 | 0.9946 | 0.0200 | darbuka:Darbuka_2_hit → cajon:Cajon_hit1 0.020; shakerS:ShakerLowFaster_Down → snare:Snare3M_HitSN 0.010; darbuka:Darbuka_2_hit → snare:Snare3M_HitSN 0.005 | 0.9979 | 0.0100 | 2400 |
| air20-hp800 | 0.9950 | 0.0100 | tom:TomL_rimS → cymbal:susCymb1_hit_stick:choked 0.010; snare:Snare3M_HitSN → agogo:agogoBell2:legacy 0.010; snare:Snare3M_HitSN → tom:TomL_rimS 0.005 | 0.9946 | 0.0100 | 2400 |

### 8 strokes

Members: `cymbal:susCymb1_hit_stick:choked`, `hihat:HiHat_HitLoose:choked`, `shakerS:ShakerLowFaster_Down`, `shakerS:ShakerLowFaster_Up`, `snare:Snare3M_HitSN`, `snare:Snare4_rimshot`, `tom:TomL_rimS`, `woodblock:wood_click`

Kit sounds in the set: 5.

Median share of energy below 400 Hz across members: 0.06. Members with more than half their energy below 400 Hz: 1.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.9969 | 0.0100 | snare:Snare4_rimshot → snare:Snare3M_HitSN 0.010; woodblock:wood_click → snare:Snare4_rimshot 0.005; snare:Snare4_rimshot → shakerS:ShakerLowFaster_Up 0.005 | 1.0000 | 0.0000 | 1600 |
| air30 | 0.9994 | 0.0050 | cymbal:susCymb1_hit_stick:choked → snare:Snare4_rimshot 0.005 | 0.9975 | 0.0050 | 1600 |
| air20 | 0.9975 | 0.0050 | snare:Snare3M_HitSN → snare:Snare4_rimshot 0.005; snare:Snare4_rimshot → snare:Snare3M_HitSN 0.005; shakerS:ShakerLowFaster_Up → cymbal:susCymb1_hit_stick:choked 0.005 | 0.9969 | 0.0100 | 1600 |
| air10 | 0.9963 | 0.0050 | shakerS:ShakerLowFaster_Up → snare:Snare3M_HitSN 0.005; cymbal:susCymb1_hit_stick:choked → snare:Snare3M_HitSN 0.005; snare:Snare4_rimshot → shakerS:ShakerLowFaster_Up 0.005 | 0.9950 | 0.0150 | 1600 |
| air20-codec | 0.9963 | 0.0100 | hihat:HiHat_HitLoose:choked → snare:Snare3M_HitSN 0.010; snare:Snare4_rimshot → tom:TomL_rimS 0.005; woodblock:wood_click → snare:Snare4_rimshot 0.005 | 0.9981 | 0.0050 | 1600 |
| air20-hp300 | 0.9938 | 0.0100 | snare:Snare4_rimshot → snare:Snare3M_HitSN 0.010; shakerS:ShakerLowFaster_Down → snare:Snare4_rimshot 0.005; shakerS:ShakerLowFaster_Up → snare:Snare3M_HitSN 0.005 | 0.9981 | 0.0050 | 1600 |
| air20-hp800 | 0.9956 | 0.0100 | snare:Snare3M_HitSN → shakerS:ShakerLowFaster_Up 0.010; snare:Snare4_rimshot → tom:TomL_rimS 0.005; snare:Snare4_rimshot → shakerS:ShakerLowFaster_Up 0.005 | 0.9994 | 0.0050 | 1600 |

## Kit-led stroke sets

A core of one kick, one snare and one hi-hat is chosen as the most separable combination, grown to the forced number of kit sounds from the kit pool, then filled from the whole pool. The cost is against the unconstrained set of the same size above.

| Size | Forced kit | Kit sounds | air20 held-out (kit-led / unconstrained) | air20 seen (kit-led / unconstrained) | air10 held-out (kit-led / unconstrained) | Worst pair air20 held-out (kit-led / unconstrained) |
|---|---|---|---|---|---|---|
| 16 | 6 | 7 | 0.9869 / 0.9963 | 0.9953 / 0.9969 | 0.9684 / 0.9884 | 0.0300 / 0.0100 |
| 12 | 6 | 6 | 0.9929 / 0.9908 | 0.9950 / 0.9958 | 0.9871 / 0.9900 | 0.0100 / 0.0150 |
| 8 | 4 | 4 | 0.9944 / 0.9975 | 0.9944 / 0.9969 | 0.9838 / 0.9963 | 0.0200 / 0.0050 |

### Kit-led, 16 strokes

Members: `agogo:Agogo_High`, `agogo:agogoBell2:legacy`, `agogo:agogoBell:legacy`, `cabasa:Cabasa1_Rub`, `cowbell:Cowbell2_Double`, `cymbal:susCymb1_hit_bell:choked`, `cymbal:susCymb1_hit_stick:choked`, `darbuka:Darbuka_4_hit`, `guiro:Guiro_Hit`, `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`, `snare:Snare4_stick`, `tamb1:Tamb1_Shake`

Kit sounds in the set: 7.

Forced kit sounds: `cymbal:susCymb1_hit_bell:choked`, `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`, `snare:Snare4_stick`

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen |
|---|---|---|---|---|---|
| digital | 0.9888 | 0.0650 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.065; snare:Snare2_HitSN → kick:bassdrum_hit:choked 0.025; cymbal:susCymb1_hit_stick:choked → kick:bassdrum_hit:choked 0.020 | 0.9959 | 0.0150 |
| air30 | 0.9894 | 0.0250 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.025; kick:bassdrum_hit:choked → cowbell:Cowbell2_Double 0.015; kick:bassdrum_hit:choked → snare:Snare4_stick 0.010 | 0.9941 | 0.0100 |
| air20 | 0.9869 | 0.0300 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.030; kick:bassdrum_hit:choked → snare:Snare4_stick 0.020; snare:Snare3M_stick → kick:bassdrum_hit:choked 0.015 | 0.9953 | 0.0100 |
| air10 | 0.9684 | 0.2150 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.215; snare:Snare3M_stick → kick:bassdrum_hit:choked 0.080; darbuka:Darbuka_4_hit → kick:bassdrum_hit:choked 0.025 | 0.9931 | 0.0200 |
| air20-codec | 0.9859 | 0.0500 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.050; snare:Snare2_HitSN → darbuka:Darbuka_4_hit 0.010; kick:bassdrum_hit:choked → agogo:agogoBell2:legacy 0.010 | 0.9941 | 0.0100 |
| air20-hp300 | 0.9903 | 0.0350 | tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.035; snare:Snare3M_stick → kick:bassdrum_hit:choked 0.020; agogo:agogoBell:legacy → cymbal:susCymb1_hit_stick:choked 0.010 | 0.9975 | 0.0050 |
| air20-hp800 | 0.9906 | 0.0150 | kick:bassdrum_hit:choked → agogo:agogoBell2:legacy 0.015; tamb1:Tamb1_Shake → shakerS:ShakerLowFaster_Down 0.010; kick:bassdrum_hit:choked → agogo:agogoBell:legacy 0.010 | 0.9934 | 0.0200 |

### Kit-led, 12 strokes

Members: `agogo:Agogo_High`, `agogo:agogoBell2:legacy`, `cowbell:Cowbell2_Double`, `cymbal:susCymb1_hit_bell:choked`, `darbuka:Darbuka_4_hit`, `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`, `snare:Snare4_stick`

Kit sounds in the set: 6.

Forced kit sounds: `cymbal:susCymb1_hit_bell:choked`, `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`, `snare:Snare4_stick`

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen |
|---|---|---|---|---|---|
| digital | 0.9933 | 0.0150 | darbuka:Darbuka_4_hit → kick:bassdrum_hit:choked 0.015; shakerS:ShakerLowFaster_Down → kick:bassdrum_hit:choked 0.015; shakerS:ShakerLowFaster_Down → snare:Snare4_stick 0.010 | 0.9950 | 0.0150 |
| air30 | 0.9900 | 0.0150 | kick:bassdrum_hit:choked → snare:Snare3M_stick 0.015; kick:bassdrum_hit:choked → agogo:agogoBell2:legacy 0.015; snare:Snare3M_stick → snare:Snare4_stick 0.010 | 0.9937 | 0.0200 |
| air20 | 0.9929 | 0.0100 | darbuka:Darbuka_4_hit → snare:Snare2_HitSN 0.010; snare:Snare3M_stick → cowbell:Cowbell2_Double 0.005; snare:Snare4_stick → agogo:agogoBell2:legacy 0.005 | 0.9950 | 0.0150 |
| air10 | 0.9871 | 0.0350 | snare:Snare3M_stick → kick:bassdrum_hit:choked 0.035; darbuka:Darbuka_4_hit → kick:bassdrum_hit:choked 0.020; snare:Snare4_stick → kick:bassdrum_hit:choked 0.020 | 0.9917 | 0.0250 |
| air20-codec | 0.9933 | 0.0100 | agogo:agogoBell2:legacy → kick:bassdrum_hit:choked 0.010; kick:bassdrum_hit:choked → shakerS:ShakerLowFaster_Down 0.010; shakerS:ShakerLowFaster_Down → snare:Snare2_HitSN 0.005 | 0.9929 | 0.0150 |
| air20-hp300 | 0.9933 | 0.0100 | snare:Snare4_stick → kick:bassdrum_hit:choked 0.010; snare:Snare3M_stick → kick:bassdrum_hit:choked 0.010; snare:Snare3M_stick → snare:Snare4_stick 0.010 | 0.9962 | 0.0150 |
| air20-hp800 | 0.9883 | 0.0250 | kick:bassdrum_hit:choked → cymbal:susCymb1_hit_bell:choked 0.025; kick:bassdrum_hit:choked → darbuka:Darbuka_4_hit 0.020; kick:bassdrum_hit:choked → snare:Snare3M_stick 0.015 | 0.9921 | 0.0200 |

### Kit-led, 8 strokes

Members: `agogo:Agogo_High`, `cowbell:Cowbell1_Hit`, `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `shakerL:LShaker_Shake1D`, `shakerS:ShakerLowFaster_Down`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`

Kit sounds in the set: 4.

Forced kit sounds: `hihat:HiHat_HitO:choked`, `kick:bassdrum_hit:choked`, `snare:Snare2_HitSN`, `snare:Snare3M_stick`

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen |
|---|---|---|---|---|---|
| digital | 0.9931 | 0.0300 | snare:Snare3M_stick → kick:bassdrum_hit:choked 0.030; cowbell:Cowbell1_Hit → kick:bassdrum_hit:choked 0.010; kick:bassdrum_hit:choked → snare:Snare3M_stick 0.005 | 0.9956 | 0.0100 |
| air30 | 0.9931 | 0.0150 | kick:bassdrum_hit:choked → snare:Snare3M_stick 0.015; kick:bassdrum_hit:choked → agogo:Agogo_High 0.015; snare:Snare3M_stick → kick:bassdrum_hit:choked 0.005 | 0.9925 | 0.0250 |
| air20 | 0.9944 | 0.0200 | snare:Snare3M_stick → kick:bassdrum_hit:choked 0.020; kick:bassdrum_hit:choked → hihat:HiHat_HitO:choked 0.010; kick:bassdrum_hit:choked → snare:Snare3M_stick 0.005 | 0.9944 | 0.0050 |
| air10 | 0.9838 | 0.0600 | snare:Snare3M_stick → kick:bassdrum_hit:choked 0.060; kick:bassdrum_hit:choked → snare:Snare2_HitSN 0.020; cowbell:Cowbell1_Hit → kick:bassdrum_hit:choked 0.015 | 0.9894 | 0.0200 |
| air20-codec | 0.9925 | 0.0150 | kick:bassdrum_hit:choked → snare:Snare3M_stick 0.015; kick:bassdrum_hit:choked → cowbell:Cowbell1_Hit 0.010; kick:bassdrum_hit:choked → shakerS:ShakerLowFaster_Down 0.010 | 0.9944 | 0.0150 |
| air20-hp300 | 0.9950 | 0.0200 | snare:Snare3M_stick → kick:bassdrum_hit:choked 0.020; kick:bassdrum_hit:choked → snare:Snare3M_stick 0.005; shakerL:LShaker_Shake1D → hihat:HiHat_HitO:choked 0.005 | 0.9975 | 0.0150 |
| air20-hp800 | 0.9888 | 0.0250 | kick:bassdrum_hit:choked → shakerS:ShakerLowFaster_Down 0.025; kick:bassdrum_hit:choked → agogo:Agogo_High 0.020; snare:Snare2_HitSN → hihat:HiHat_HitO:choked 0.015 | 0.9925 | 0.0250 |

## Kicks and toms: dependence on low frequencies

Share of each stroke's energy (first 300 ms) below 300 and 500 Hz, and accuracy on held-out takes at 20 dB with the speaker high-pass fixed at 300 Hz versus 800 Hz. *All candidates*: the chosen model with every candidate competing. *Kit-led set*: retrained on the largest kit-led set, where the stroke is a member.

| Stroke | <300 Hz | <500 Hz | All candidates, hp300 | All candidates, hp800 | Kit-led set, hp300 | Kit-led set, hp800 |
|---|---|---|---|---|---|---|
| `kick:BDrumNew_hit` | 0.99 | 1.00 | 0.635 | 0.640 | — | — |
| `kick:bassdrum_hit:choked` | 0.99 | 1.00 | 0.905 | 0.605 | 0.995 | 0.955 |
| `tom:TomH_HitM` | 0.69 | 0.96 | 0.740 | 0.640 | — | — |
| `tom:TomH_HitS` | 0.71 | 0.94 | 0.525 | 0.595 | — | — |
| `tom:TomH_rimFLS` | 0.00 | 0.03 | 0.015 | 0.070 | — | — |
| `tom:TomH_rimS` | 0.01 | 0.05 | 0.880 | 0.860 | — | — |
| `tom:TomL_HitM:choked` | 0.95 | 0.99 | 0.645 | 0.500 | — | — |
| `tom:TomL_HitS:choked` | 0.90 | 0.97 | 0.660 | 0.725 | — | — |
| `tom:TomL_rimFLS` | 0.04 | 0.10 | 0.000 | 0.005 | — | — |
| `tom:TomL_rimS` | 0.02 | 0.06 | 0.960 | 0.975 | — | — |

## Kit sounds: decay and masking

A stroke masks the next one at 125 ms spacing when its envelope 125 ms after the peak is above -12 dB relative to the peak, or it decays for more than 1.5 s. Masking kit sounds are replaced by a choked version: the first 120 ms with a 30 ms fade, as a gated or hand-choked kit sound.

| Kit sound | Takes | Decay to −40 dB | Level at 125 ms | <300 Hz | <500 Hz | Decision |
|---|---|---|---|---|---|---|
| `cymbal:susCymb1_bow` | 4 | 7884 ms | -3.2 dB | 0.00 | 0.01 | excluded: gesture |
| `cymbal:susCymb1_cresc_1.5s` | 1 | 8469 ms | -5.0 dB | 0.03 | 0.85 | excluded: gesture |
| `cymbal:susCymb1_cresc_2s` | 1 | 8974 ms | -2.7 dB | 0.02 | 0.96 | excluded: gesture |
| `cymbal:susCymb1_cresc_4s` | 1 | 9730 ms | -5.0 dB | 0.02 | 0.80 | excluded: gesture |
| `cymbal:susCymb1_cresc_7.5s` | 1 | 12489 ms | -3.3 dB | 0.01 | 0.90 | excluded: gesture |
| `cymbal:susCymb1_hit` | 4 | 10600 ms | -6.6 dB | 0.00 | 0.34 | choked to 120 ms |
| `cymbal:susCymb1_hit_bell` | 3 | 4427 ms | -9.8 dB | 0.00 | 0.06 | choked to 120 ms |
| `cymbal:susCymb1_hit_stick` | 3 | 6874 ms | -9.3 dB | 0.00 | 0.07 | choked to 120 ms |
| `cymbal:susCymb1_roll_nloop` | 3 | 29626 ms | -5.2 dB | 0.01 | 0.95 | excluded: gesture |
| `cymbal:susCymb1_roll_rel` | 3 | 4119 ms | -4.2 dB | 0.01 | 0.43 | excluded: gesture |
| `cymbal:susCymb1_scrape` | 1 | 7051 ms | -9.6 dB | 0.00 | 0.01 | excluded: gesture |
| `cymbal:susCymb2_bowed` | 1 | 11169 ms | -3.6 dB | 0.00 | 0.08 | excluded: gesture |
| `cymbal:susCymb2_cresc_2.5s2` | 1 | 9371 ms | -1.2 dB | 0.05 | 0.26 | excluded: gesture |
| `cymbal:susCymb2_cresc_4s` | 1 | 8534 ms | -2.9 dB | 0.39 | 0.64 | excluded: gesture |
| `cymbal:susCymb2_cresc_7s` | 1 | 12058 ms | -2.1 dB | 0.13 | 0.53 | excluded: gesture |
| `cymbal:susCymb2_hit` | 5 | 8823 ms | -4.5 dB | 0.01 | 0.04 | choked to 120 ms |
| `cymbal:susCymb2_hit_bell` | 2 | 3016 ms | -20.1 dB | 0.00 | 0.01 | choked to 120 ms |
| `cymbal:susCymb2_hit_stick` | 3 | 5839 ms | -10.1 dB | 0.00 | 0.02 | choked to 120 ms |
| `cymbal:susCymb2_roll_nloop` | 3 | 18238 ms | -5.2 dB | 0.11 | 0.73 | excluded: gesture |
| `cymbal:susCymb2_roll_rel` | 2 | 5650 ms | -3.2 dB | 0.11 | 0.16 | excluded: gesture |
| `cymbal:susCymb2_scrape` | 1 | 10436 ms | -7.4 dB | 0.00 | 0.00 | excluded: gesture |
| `hihat:HiHat_Close` | 2 | 309 ms | -24.6 dB | 0.11 | 0.19 | candidate |
| `hihat:HiHat_HitC` | 8 | 306 ms | -23.8 dB | 0.01 | 0.05 | candidate |
| `hihat:HiHat_HitLoose` | 2 | 454 ms | -6.3 dB | 0.00 | 0.02 | choked to 120 ms |
| `hihat:HiHat_HitO` | 2 | 1630 ms | -3.6 dB | 0.00 | 0.04 | choked to 120 ms |
| `hihat:HiHat_HitOC` | 1 | 541 ms | -25.7 dB | 0.01 | 0.05 | excluded: one take |
| `kick:BDrumNew_hit` | 8 | 1080 ms | -18.1 dB | 0.99 | 1.00 | candidate |
| `kick:bassdrum_cresc_med` | 1 | 17353 ms | -11.4 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_cresc_short` | 1 | 8702 ms | -15.4 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_hit` | 8 | 5569 ms | -8.4 dB | 1.00 | 1.00 | choked to 120 ms |
| `kick:bassdrum_roll` | 4 | 12974 ms | -7.5 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_roll_fast` | 4 | 10866 ms | -8.3 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_roll_fast_rel` | 4 | 6994 ms | -8.2 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_roll_rel` | 4 | 7017 ms | -11.0 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_rub10` | 1 | 6496 ms | -4.4 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_rub12` | 1 | 3674 ms | -1.0 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_rub2` | 1 | 7578 ms | -3.1 dB | 1.00 | 1.00 | excluded: gesture |
| `kick:bassdrum_rub7` | 1 | 3441 ms | -5.1 dB | 1.00 | 1.00 | excluded: gesture |
| `snare:RopeSnare_hi_sn` | 8 | 1900 ms | -9.6 dB | 0.94 | 0.96 | choked to 120 ms |
| `snare:RopeSnare_low_ns` | 6 | 1463 ms | -12.0 dB | 0.97 | 0.99 | candidate |
| `snare:RopeSnare_low_sn` | 6 | 2454 ms | -11.4 dB | 0.95 | 0.97 | choked to 120 ms |
| `snare:RopeSnare_low_tsn` | 8 | 1630 ms | -8.8 dB | 0.94 | 0.97 | choked to 120 ms |
| `snare:RopeSnare_sidestick` | 2 | 896 ms | -21.1 dB | 0.16 | 0.21 | candidate |
| `snare:RopeSnare_stick` | 2 | 1040 ms | -25.2 dB | 0.09 | 0.11 | candidate |
| `snare:Snare2_HitNS` | 8 | 391 ms | -16.4 dB | 0.94 | 0.97 | candidate |
| `snare:Snare2_HitSN` | 10 | 394 ms | -26.4 dB | 0.38 | 0.77 | candidate |
| `snare:Snare2_rollNS` | 4 | 6090 ms | -11.9 dB | 0.92 | 0.97 | excluded: gesture |
| `snare:Snare2_rollSN` | 3 | 7555 ms | -11.7 dB | 0.44 | 0.77 | excluded: gesture |
| `snare:Snare2_stick` | 2 | 771 ms | -31.2 dB | 0.01 | 0.01 | candidate |
| `snare:Snare2_taps` | 2 | 1192 ms | -29.1 dB | 0.04 | 0.07 | excluded: gesture |
| `snare:Snare3M_HitNS` | 6 | 466 ms | -21.5 dB | 0.95 | 0.98 | candidate |
| `snare:Snare3M_HitSN` | 8 | 436 ms | -26.3 dB | 0.86 | 0.92 | candidate |
| `snare:Snare3M_Xstick` | 2 | 1066 ms | -25.5 dB | 0.26 | 0.41 | candidate |
| `snare:Snare3M_rollNS` | 2 | 6440 ms | -9.8 dB | 0.87 | 0.99 | excluded: gesture |
| `snare:Snare3M_rollSN` | 2 | 6880 ms | -11.3 dB | 0.74 | 0.84 | excluded: gesture |
| `snare:Snare3M_stick` | 2 | 842 ms | -27.1 dB | 0.00 | 0.01 | candidate |
| `snare:Snare3M_taps` | 2 | 894 ms | -28.6 dB | 0.03 | 0.05 | excluded: gesture |
| `snare:Snare4_HitSN` | 6 | 817 ms | -20.6 dB | 0.69 | 0.82 | candidate |
| `snare:Snare4_Xstick` | 2 | 888 ms | -23.9 dB | 0.21 | 0.46 | candidate |
| `snare:Snare4_rimshot` | 4 | 1231 ms | -15.3 dB | 0.17 | 0.61 | candidate |
| `snare:Snare4_rollSN` | 3 | 8246 ms | -9.4 dB | 0.69 | 0.79 | excluded: gesture |
| `snare:Snare4_stick` | 2 | 674 ms | -30.2 dB | 0.00 | 0.00 | candidate |
| `snare:Snare4_taps` | 2 | 746 ms | -29.8 dB | 0.02 | 0.02 | excluded: gesture |
| `tom:TomH_HitM` | 6 | 708 ms | -14.5 dB | 0.69 | 0.96 | candidate |
| `tom:TomH_HitS` | 6 | 806 ms | -14.3 dB | 0.71 | 0.94 | candidate |
| `tom:TomH_RollM` | 2 | 8699 ms | -11.1 dB | 0.68 | 0.97 | excluded: gesture |
| `tom:TomH_RollS` | 2 | 9274 ms | -10.6 dB | 0.36 | 0.91 | excluded: gesture |
| `tom:TomH_rimFLS` | 2 | 876 ms | -30.2 dB | 0.00 | 0.03 | candidate |
| `tom:TomH_rimS` | 4 | 756 ms | -27.4 dB | 0.01 | 0.05 | candidate |
| `tom:TomL_HitM` | 6 | 862 ms | -10.7 dB | 0.82 | 0.95 | choked to 120 ms |
| `tom:TomL_HitS` | 6 | 854 ms | -11.1 dB | 0.84 | 0.94 | choked to 120 ms |
| `tom:TomL_RollM` | 2 | 8444 ms | -8.6 dB | 0.92 | 0.98 | excluded: gesture |
| `tom:TomL_RollS` | 2 | 8105 ms | -7.8 dB | 0.87 | 0.95 | excluded: gesture |
| `tom:TomL_rimFLS` | 2 | 1300 ms | -24.6 dB | 0.04 | 0.10 | candidate |
| `tom:TomL_rimS` | 4 | 691 ms | -23.6 dB | 0.02 | 0.06 | candidate |

## Per-stroke accuracy, all candidates

Chosen model, `air20`, held-out takes, all 87 candidates competing. Low scores mostly mean a near-twin exists in the pool, not that the stroke is unusable.

| Stroke | Accuracy | Most often mistaken for |
|---|---|---|
| `agogo:Agogo_High` | 1.000 | `—` |
| `cowbell:Cowbell2_Double` | 1.000 | `—` |
| `cymbal:susCymb1_hit_bell:choked` | 1.000 | `—` |
| `cabasa:Cabasa1_Rub` | 0.995 | `hihat:HiHat_HitC` |
| `cymbal:susCymb1_hit_stick:choked` | 0.995 | `snare:RopeSnare_hi_sn:choked` |
| `shakerL:LShaker_Shake1D` | 0.995 | `guiro:guiro_short:legacy` |
| `cowbell:Cowbell1_Normal` | 0.990 | `tom:TomL_HitM:choked` |
| `cowbell:Cowbell2_Muted` | 0.990 | `conga:Tumba_HitFM` |
| `snare:Snare2_HitSN` | 0.990 | `kick:BDrumNew_hit` |
| `agogo:agogoBell2:legacy` | 0.985 | `guiro:guiro_short:legacy` |
| `agogo:agogoBell3:legacy` | 0.985 | `conga:Tumba_HitN` |
| `shakerS:ShakerDouble_Down` | 0.985 | `shakerS:ShakerHighFaster_Down` |
| `snare:Snare3M_Xstick` | 0.985 | `slit:LogDrumLo_MedM` |
| `agogo:Agogo_Low` | 0.980 | `shakerL:LShaker_Hit` |
| `darbuka:Darbuka_2_hit` | 0.980 | `bongo:BongoH_HitMuted1` |
| `snare:Snare3M_HitSN` | 0.980 | `slit:LogDrumLo_MedM` |
| `woodblock:wood_click` | 0.980 | `kick:bassdrum_hit:choked` |
| `shakerL:LShaker_Hit` | 0.975 | `hihat:HiHat_HitC` |
| `snare:Snare4_rimshot` | 0.975 | `bongo:BongoL_HitMuted2` |
| `snare:Snare4_stick` | 0.975 | `agogo:agogoBell3:legacy` |
| `snare:Snare4_Xstick` | 0.970 | `conga:Tumba_HitN` |
| `tom:TomL_rimS` | 0.970 | `tom:TomL_HitS:choked` |
| `agogo:agogoBell:legacy` | 0.960 | `agogo:agogoBell3:legacy` |
| `shakerS:ShakerLowFaster_Down` | 0.955 | `shakerS:ShakerHighFaster_Down` |
| `cowbell:Cowbell1_Hit` | 0.945 | `cowbell:Cowbell2_Normal` |
| `darbuka:Darbuka_4_hit` | 0.940 | `darbuka:Darbuka_2_hit` |
| `shakerS:ShakerLowFaster_Up` | 0.940 | `shakerS:ShakerHighFaster_Up` |
| `snare:Snare3M_HitNS` | 0.940 | `kick:BDrumNew_hit` |
| `darbuka:Darbuka_3_hit` | 0.935 | `kick:BDrumNew_hit` |
| `cabasa:Cabasa1_Hit` | 0.925 | `hihat:HiHat_Close` |
| `guiro:Guiro_Hit` | 0.925 | `bongo:BongoH_HitMuted1` |
| `snare:Snare2_HitNS` | 0.925 | `bongo:BongoL_HitMuted2` |
| `snare:Snare4_HitSN` | 0.925 | `snare:Snare3M_HitSN` |
| `snare:Snare3M_stick` | 0.920 | `snare:Snare2_stick` |
| `cajon:Cajon_hit1` | 0.915 | `cajon:Cajon_hit2` |
| `shakerS:ShakerHighFaster_Down` | 0.915 | `shakerS:ShakerDouble_Down` |
| `tom:TomH_rimS` | 0.910 | `claps:SoloClap` |
| `claps:SoloClap` | 0.895 | `conga:Conga_HitN` |
| `hihat:HiHat_HitC` | 0.885 | `hihat:HiHat_HitLoose:choked` |
| `tamb1:Tamb1_Shake` | 0.870 | `shakerL:LShaker_Shake1D` |
| `guiro:guiro_short:legacy` | 0.865 | `snare:Snare4_rimshot` |
| `snare:RopeSnare_low_ns` | 0.860 | `snare:Snare2_HitNS` |
| `slit:LogDrumLo_MedM` | 0.855 | `conga:Quinto_HitFM1` |
| `snare:RopeSnare_stick` | 0.850 | `snare:RopeSnare_sidestick` |
| `cowbell:Cowbell2_Normal` | 0.840 | `cowbell:Cowbell1_Hit` |
| `conga:Quinto_HitN` | 0.830 | `conga:Conga_HitN` |
| `cymbal:susCymb1_hit:choked` | 0.820 | `cymbal:susCymb2_hit:choked` |
| `shakerS:ShakerDouble_Up` | 0.795 | `shakerS:ShakerHighFaster_Down` |
| `shakerS:ShakerHighFaster_Up` | 0.780 | `shakerS:ShakerLowFaster_Up` |
| `claps:Clap` | 0.770 | `guiro:Guiro_Hit` |
| `kick:bassdrum_hit:choked` | 0.750 | `kick:BDrumNew_hit` |
| `bongo:BongoL_Hit1` | 0.730 | `bongo:BongoL_HitMuted2` |
| `bongo:BongoL_HitMuted2` | 0.730 | `bongo:BongoL_Hit1` |
| `hihat:HiHat_HitLoose:choked` | 0.725 | `hihat:HiHat_HitO:choked` |
| `snare:RopeSnare_hi_sn:choked` | 0.725 | `snare:RopeSnare_low_tsn:choked` |
| `tom:TomL_HitS:choked` | 0.720 | `tom:TomL_HitM:choked` |
| `cymbal:susCymb2_hit_stick:choked` | 0.715 | `hihat:HiHat_HitO:choked` |
| `bongo:BongoH_HitMuted1` | 0.710 | `bongo:BongoH_Hit1` |
| `frame:HDrumL_HitMuted` | 0.705 | `frame:HDrumS_HitMuted` |
| `hihat:HiHat_Close` | 0.695 | `hihat:HiHat_HitC` |
| `cymbal:susCymb2_hit:choked` | 0.690 | `cymbal:susCymb1_hit:choked` |
| `snare:RopeSnare_low_sn:choked` | 0.685 | `snare:RopeSnare_low_tsn:choked` |
| `conga:Quinto_HitFM1` | 0.675 | `conga:Conga_HitFM` |
| `tom:TomH_HitM` | 0.665 | `tom:TomH_HitS` |
| `cajon:Cajon_hit2` | 0.660 | `cajon:Cajon_hit3` |
| `snare:RopeSnare_low_tsn:choked` | 0.655 | `snare:RopeSnare_hi_sn:choked` |
| `cajon:Cajon_hit3` | 0.635 | `cajon:Cajon_hit2` |
| `kick:BDrumNew_hit` | 0.625 | `kick:bassdrum_hit:choked` |
| `conga:Conga_HitN` | 0.620 | `conga:Tumba_HitN` |
| `tom:TomH_HitS` | 0.610 | `tom:TomH_HitM` |
| `tom:TomL_HitM:choked` | 0.595 | `tom:TomL_HitS:choked` |
| `bongo:BongoH_Hit1` | 0.585 | `bongo:BongoH_HitMuted1` |
| `hihat:HiHat_HitO:choked` | 0.585 | `hihat:HiHat_HitLoose:choked` |
| `conga:Tumba_HitN` | 0.575 | `conga:Conga_HitN` |
| `darbuka:Darbuka_5_hit` | 0.575 | `tom:TomH_rimFLS` |
| `snare:RopeSnare_sidestick` | 0.535 | `snare:RopeSnare_stick` |
| `tamb2:Tamb2_Hit` | 0.505 | `tamb2:Tamb2_Shake` |
| `cowbell:Cowbell1_Muted` | 0.480 | `snare:RopeSnare_sidestick` |
| `frame:HDrumS_HitMuted` | 0.455 | `frame:HDrumL_HitMuted` |
| `conga:Tumba_HitFM` | 0.415 | `conga:Conga_HitFM` |
| `conga:Conga_HitFM` | 0.300 | `conga:Quinto_HitFM1` |
| `cymbal:susCymb2_hit_bell:choked` | 0.110 | `snare:Snare4_stick` |
| `snare:Snare2_stick` | 0.045 | `snare:Snare3M_stick` |
| `tom:TomH_rimFLS` | 0.040 | `tom:TomL_rimFLS` |
| `woodblock:wood_click3` | 0.030 | `woodblock:wood_click` |
| `tom:TomL_rimFLS` | 0.015 | `tom:TomH_rimFLS` |
| `tamb2:Tamb2_Shake` | 0.000 | `tamb2:Tamb2_Hit` |

## Clave timeline coexistence

Son clave (slots 0, 3, 6, 10, 12 of 16) over the kit-led 16-stroke set. `reserved`: data strokes never fall on clave slots; `overlay`: data strokes on every slot, claves on top. Claves played at 0 dB or −6 dB relative to data strokes. Detector: logistic regression on the 50 ms window at each slot. `cycle exact` = every one of 16 slot decisions in a cycle right.

| Mode | Clave level | Condition | Hit rate | False alarms | Cycle exact | Data acc. on clave slots | Data acc. elsewhere |
|---|---|---|---|---|---|---|---|
| reserved | +0dB | digital | 0.9960 | 0.0036 | 0.940 | — | 0.965 |
| reserved | +0dB | air30 | 0.9820 | 0.0055 | 0.850 | — | 0.989 |
| reserved | +0dB | air20 | 0.9640 | 0.0009 | 0.840 | — | 0.988 |
| reserved | +0dB | air10 | 0.8840 | 0.0000 | 0.590 | — | 0.978 |
| reserved | +0dB | air20-codec | 0.9300 | 0.0018 | 0.690 | — | 0.985 |
| reserved | -6dB | digital | 0.9920 | 0.0045 | 0.920 | — | 0.963 |
| reserved | -6dB | air30 | 0.9840 | 0.0091 | 0.830 | — | 0.985 |
| reserved | -6dB | air20 | 0.9700 | 0.0073 | 0.810 | — | 0.989 |
| reserved | -6dB | air10 | 0.9080 | 0.0018 | 0.630 | — | 0.986 |
| reserved | -6dB | air20-codec | 0.9420 | 0.0064 | 0.700 | — | 0.981 |
| overlay | +0dB | digital | 0.8780 | 0.0591 | 0.250 | 0.922 | 0.954 |
| overlay | +0dB | air30 | 0.8880 | 0.0564 | 0.330 | 0.942 | 0.969 |
| overlay | +0dB | air20 | 0.8760 | 0.0418 | 0.300 | 0.924 | 0.967 |
| overlay | +0dB | air10 | 0.8260 | 0.0155 | 0.310 | 0.864 | 0.967 |
| overlay | +0dB | air20-codec | 0.8780 | 0.0400 | 0.330 | 0.912 | 0.975 |
| overlay | -6dB | digital | 0.8620 | 0.0909 | 0.180 | 0.924 | 0.964 |
| overlay | -6dB | air30 | 0.8620 | 0.0873 | 0.160 | 0.978 | 0.985 |
| overlay | -6dB | air20 | 0.8480 | 0.0709 | 0.150 | 0.972 | 0.978 |
| overlay | -6dB | air10 | 0.8120 | 0.0436 | 0.170 | 0.920 | 0.975 |
| overlay | -6dB | air20-codec | 0.8640 | 0.0927 | 0.190 | 0.944 | 0.988 |

## Samples

Excluded from candidates: `bongo:BongoH_Roll` (sustained gesture, decays in 2.6 s and would mask the following strokes), `bongo:BongoL_Roll` (sustained gesture, decays in 2.2 s and would mask the following strokes), `cymbal:susCymb1_bow` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_cresc_1.5s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_cresc_2s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_cresc_4s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_cresc_7.5s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_hit` (tail masks the next stroke (-6.6 dB at 125 ms, decay 10.6 s); replaced by `cymbal:susCymb1_hit:choked`), `cymbal:susCymb1_hit_bell` (tail masks the next stroke (-9.8 dB at 125 ms, decay 4.4 s); replaced by `cymbal:susCymb1_hit_bell:choked`), `cymbal:susCymb1_hit_stick` (tail masks the next stroke (-9.3 dB at 125 ms, decay 6.9 s); replaced by `cymbal:susCymb1_hit_stick:choked`), `cymbal:susCymb1_roll_nloop` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_roll_rel` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb1_scrape` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_bowed` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_cresc_2.5s2` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_cresc_4s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_cresc_7s` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_hit` (tail masks the next stroke (-4.5 dB at 125 ms, decay 8.8 s); replaced by `cymbal:susCymb2_hit:choked`), `cymbal:susCymb2_hit_bell` (tail masks the next stroke (-20.1 dB at 125 ms, decay 3.0 s); replaced by `cymbal:susCymb2_hit_bell:choked`), `cymbal:susCymb2_hit_stick` (tail masks the next stroke (-10.1 dB at 125 ms, decay 5.8 s); replaced by `cymbal:susCymb2_hit_stick:choked`), `cymbal:susCymb2_roll_nloop` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_roll_rel` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `cymbal:susCymb2_scrape` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `darbuka:Darbuka_1_hit` (sustained gesture, decays in 0.8 s and would mask the following strokes), `frame:HDrumL_Hand` (fewer than two usable takes), `frame:HDrumL_Hit` (sustained gesture, decays in 1.1 s and would mask the following strokes), `frame:HDrumS_Hand` (fewer than two usable takes), `frame:HDrumS_Hit` (sustained gesture, decays in 1.1 s and would mask the following strokes), `guiro:Guiro_Fast` (fewer than two usable takes), `guiro:Guiro_Med` (fewer than two usable takes), `guiro:Guiro_Slow` (fewer than two usable takes), `guiro:guiro_long:legacy` (sustained gesture, decays in 0.7 s and would mask the following strokes), `guiro:guiro_superlong:legacy` (fewer than two usable takes), `hihat:HiHat_HitLoose` (tail masks the next stroke (-6.3 dB at 125 ms, decay 0.5 s); replaced by `hihat:HiHat_HitLoose:choked`), `hihat:HiHat_HitO` (tail masks the next stroke (-3.6 dB at 125 ms, decay 1.6 s); replaced by `hihat:HiHat_HitO:choked`), `hihat:HiHat_HitOC` (fewer than two usable takes), `kick:bassdrum_cresc_med` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_cresc_short` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_hit` (tail masks the next stroke (-8.4 dB at 125 ms, decay 5.6 s); replaced by `kick:bassdrum_hit:choked`), `kick:bassdrum_roll` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_roll_fast` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_roll_fast_rel` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_roll_rel` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_rub10` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_rub12` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_rub2` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `kick:bassdrum_rub7` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `shakerL:LShaker_Shake1U` (sustained gesture, decays in 0.5 s and would mask the following strokes), `shakerS:Shaker_Roll_Fast` (sustained gesture, decays in 3.5 s and would mask the following strokes), `shakerS:Shaker_Slap` (sustained gesture, decays in 0.7 s and would mask the following strokes), `slit:LogDrumHi_MedM` (sustained gesture, decays in 0.7 s and would mask the following strokes), `snare:RopeSnare_hi_sn` (tail masks the next stroke (-9.6 dB at 125 ms, decay 1.9 s); replaced by `snare:RopeSnare_hi_sn:choked`), `snare:RopeSnare_low_sn` (tail masks the next stroke (-11.4 dB at 125 ms, decay 2.5 s); replaced by `snare:RopeSnare_low_sn:choked`), `snare:RopeSnare_low_tsn` (tail masks the next stroke (-8.8 dB at 125 ms, decay 1.6 s); replaced by `snare:RopeSnare_low_tsn:choked`), `snare:Snare2_rollNS` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare2_rollSN` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare2_taps` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare3M_rollNS` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare3M_rollSN` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare3M_taps` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare4_rollSN` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `snare:Snare4_taps` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `tamb1:Tamb1_Hit` (sustained gesture, decays in 0.7 s and would mask the following strokes), `tamb1:Tamb1_Roll` (sustained gesture, decays in 9.2 s and would mask the following strokes), `tamb2:Tamb2_Roll` (sustained gesture, decays in 9.0 s and would mask the following strokes), `tom:TomH_RollM` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `tom:TomH_RollS` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `tom:TomL_HitM` (tail masks the next stroke (-10.7 dB at 125 ms, decay 0.9 s); replaced by `tom:TomL_HitM:choked`), `tom:TomL_HitS` (tail masks the next stroke (-11.1 dB at 125 ms, decay 0.9 s); replaced by `tom:TomL_HitS:choked`), `tom:TomL_RollM` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `tom:TomL_RollS` (playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke), `woodblock:wood_click2` (fewer than two usable takes).

Near-identical takes (correlation ≥ 0.995, kept in one fold): `Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr1.wav` ≈ `Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr2.wav` (0.9955); `Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v2_rr1_Sum.wav` ≈ `Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v2_rr2_Sum.wav` (0.9976); `Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v3_rr1_Sum.wav` ≈ `Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_v3_rr2_Sum.wav` (0.9964); `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_mp1.wav` ≈ `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_mp2.wav` (0.9956); `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl1_rr1.wav` ≈ `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl1_rr2.wav` (0.9966); `Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_v4_rr1_Mid.wav` ≈ `Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_v4_rr2_Mid.wav` (0.996); `Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_v5_rr1_Mid.wav` ≈ `Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_v5_rr2_Mid.wav` (0.9995).

Flagged files:

- `Idiophones/Struck Idiophones/Cajon/Cajon_hit3_f_rr1.wav`: 7 clipped samples
- `Idiophones/Struck Idiophones/Claps/Clap_rr1.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Claps/Clap_rr2.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Claps/Clap_rr3.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Claps/Clap_rr4.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Claps/Clap_rr5.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Claps/Clap_rr6.wav`: sample rate 48000
- `Idiophones/Struck Idiophones/Guiro/Legacy/guiro_superlong.wav`: near-silent: peak -45.1 dBFS
- `Idiophones/Struck Idiophones/Guiro/Legacy/gurio_long4.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_Down_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_Up_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_Up_rr2.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerHighFaster_Down_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerHighFaster_Down_rr2.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerHighFaster_Up_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerLowFaster_Down_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerLowFaster_Down_rr2.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerLowFaster_Up_rr2.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Shaker, Small/Mid_Shaker_Roll_Fast_rr1.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_bow_13.wav`: 808.0 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_bow_17.wav`: 630.9 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_bow_20.wav`: 922.7 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_bow_7.wav`: 126.8 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_1.5s.wav`: 284.2 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_2s.wav`: 184.6 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_4s.wav`: 1011.1 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_7.5s.wav`: 1588.7 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_roll_f1_nloop.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_roll_ff2_nloop.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_roll_mp1_nloop.wav`: tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_bowed_2.wav`: near-silent: peak -46.1 dBFS
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_bowed_6.wav`: near-silent: peak -50.1 dBFS; tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_cresc_2.5s2.wav`: 902.6 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_cresc_4s.wav`: 1781.5 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_cresc_7s.wav`: 2334.5 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_roll_f1_nloop.wav`: 755.2 ms leading silence; tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_roll_fff1_nloop.wav`: 443.9 ms leading silence; tail cut off (end still above -26 dB)
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_roll_pp1_nloop.wav`: 279.0 ms leading silence
- `Idiophones/Struck Idiophones/Suspended Cymbal 2/susCymb2_roll_pp1_rel.wav`: near-silent: peak -46.5 dBFS
- `Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Roll_v1_rr1_Mid.wav`: 669.9 ms leading silence
- `Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Shake_rr1_Mid.wav`: 122.0 ms leading silence
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_cresc_med.wav`: 2811.4 ms leading silence
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_cresc_short.wav`: 3281.0 ms leading silence
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_fast_f.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_fast_mf.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_fast_mp.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_fast_pp.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_ff.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_mf.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_mp.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_roll_pp.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_rub10.wav`: 125.1 ms leading silence
- `Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_rub2.wav`: 138.3 ms leading silence
- `Membranophones/Struck Membranophones/Conga/Tumba_HitN_v1_rr1_Sum.wav`: near-silent: peak -57.8 dBFS
- `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl2_rr2.wav`: 2 clipped samples
- `Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hand_rr1_Sum.wav`: near-silent: peak -56.0 dBFS
- `Membranophones/Struck Membranophones/Frame Drum/HDrumS_Hand_v1_rr1_Sum.wav`: near-silent: peak -60.5 dBFS
- `Membranophones/Struck Membranophones/Snare Drum, Modern 2/Snare3M_taps_v4_rr1_Mid.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Hi/RopeSnare_hi_sn_Main_vl1_rr2.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Low/RopeSnare_low_ns_Main_vl1_rr2.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl1_rr1.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl1_rr2.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Low/RopeSnare_low_tsn_Main_vl1_rr1.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Snare Drum, Rope Tension/Low/RopeSnare_low_tsn_Main_vl1_rr2.wav`: tail cut off (end still above -26 dB)
- `Membranophones/Struck Membranophones/Tom 1/Mallet/TomH_RollM_v1_rr1_Mid.wav`: 104.4 ms leading silence
- `Membranophones/Struck Membranophones/Tom 2/Mallet/TomL_RollM_v1_rr1_Mid.wav`: 336.9 ms leading silence

Conga articulation evidence (medians):

| Drum | HitN pitch | HitFM pitch | HitN centroid | HitFM centroid | HitN decay | HitFM decay |
|---|---|---|---|---|---|---|
| Quinto | 215 Hz | 80 Hz | 1736 Hz | 904 Hz | 535 ms | 512 ms |
| Conga | 164 Hz | 84 Hz | 1363 Hz | 1572 Hz | 573 ms | 574 ms |
| Tumba | 138 Hz | 83 Hz | 1531 Hz | 1879 Hz | 584 ms | 480 ms |

Per-class medians:

| Stroke | Takes | Decay to −40 dB | Centroid | <200 Hz | <400 Hz | Dominant pitch |
|---|---|---|---|---|---|---|
| `agogo:Agogo_High` | 3 | 426 ms | 7335 Hz | 0.00 | 0.00 | 1047 Hz |
| `agogo:Agogo_Low` | 2 | 1126 ms | 6652 Hz | 0.00 | 0.00 | 1047 Hz |
| `agogo:agogoBell2:legacy` | 3 | 575 ms | 6536 Hz | 0.00 | 0.00 | 1200 Hz |
| `agogo:agogoBell3:legacy` | 5 | 366 ms | 6347 Hz | 0.00 | 0.00 | 697 Hz |
| `agogo:agogoBell:legacy` | 2 | 1066 ms | 7376 Hz | 0.00 | 0.00 | 726 Hz |
| `bongo:BongoH_Hit1` | 6 | 418 ms | 1603 Hz | 0.00 | 0.54 | 462 Hz |
| `bongo:BongoH_HitMuted1` | 6 | 404 ms | 1770 Hz | 0.00 | 0.45 | 462 Hz |
| `bongo:BongoH_Roll` | 2 | 2590 ms | 1609 Hz | 0.00 | 0.53 | 377 Hz |
| `bongo:BongoL_Hit1` | 6 | 426 ms | 1062 Hz | 0.00 | 0.94 | 263 Hz |
| `bongo:BongoL_HitMuted2` | 6 | 420 ms | 1198 Hz | 0.05 | 0.90 | 237 Hz |
| `bongo:BongoL_Roll` | 2 | 2200 ms | 1224 Hz | 0.01 | 0.89 | 264 Hz |
| `cabasa:Cabasa1_Hit` | 2 | 175 ms | 11670 Hz | 0.00 | 0.00 | 1057 Hz |
| `cabasa:Cabasa1_Rub` | 4 | 304 ms | 11917 Hz | 0.00 | 0.00 | 120 Hz |
| `cajon:Cajon_hit1` | 6 | 273 ms | 4624 Hz | 0.54 | 0.65 | 80 Hz |
| `cajon:Cajon_hit2` | 6 | 274 ms | 3420 Hz | 0.97 | 0.99 | 81 Hz |
| `cajon:Cajon_hit3` | 6 | 296 ms | 3404 Hz | 0.99 | 1.00 | 81 Hz |
| `claps:Clap` | 6 | 224 ms | 5586 Hz | 0.00 | 0.01 | 1027 Hz |
| `claps:SoloClap` | 4 | 80 ms | 3780 Hz | 0.00 | 0.00 | 864 Hz |
| `claves:Claves1_Hit` | 3 | 388 ms | 3462 Hz | 0.00 | 0.00 | 1193 Hz |
| `claves:Claves2_Hit` | 3 | 386 ms | 4396 Hz | 0.00 | 0.00 | 67 Hz |
| `claves:claves:legacy` | 6 | 221 ms | 5452 Hz | 0.00 | 0.00 | 58 Hz |
| `conga:Conga_HitFM` | 4 | 574 ms | 1572 Hz | 0.79 | 0.94 | 84 Hz |
| `conga:Conga_HitN` | 6 | 573 ms | 1363 Hz | 0.96 | 0.99 | 164 Hz |
| `conga:Quinto_HitFM1` | 4 | 512 ms | 904 Hz | 0.64 | 0.93 | 80 Hz |
| `conga:Quinto_HitN` | 6 | 535 ms | 1736 Hz | 0.08 | 0.99 | 215 Hz |
| `conga:Tumba_HitFM` | 6 | 480 ms | 1879 Hz | 0.93 | 0.97 | 83 Hz |
| `conga:Tumba_HitN` | 8 | 584 ms | 1531 Hz | 0.90 | 0.99 | 138 Hz |
| `cowbell:Cowbell1_Hit` | 3 | 375 ms | 3600 Hz | 0.00 | 0.00 | 472 Hz |
| `cowbell:Cowbell1_Muted` | 2 | 296 ms | 5204 Hz | 0.00 | 0.00 | 666 Hz |
| `cowbell:Cowbell1_Normal` | 2 | 392 ms | 3788 Hz | 0.00 | 0.00 | 693 Hz |
| `cowbell:Cowbell2_Double` | 2 | 344 ms | 4906 Hz | 0.00 | 0.00 | 457 Hz |
| `cowbell:Cowbell2_Muted` | 2 | 304 ms | 6102 Hz | 0.00 | 0.00 | 458 Hz |
| `cowbell:Cowbell2_Normal` | 2 | 332 ms | 3527 Hz | 0.00 | 0.00 | 458 Hz |
| `cymbal:susCymb1_bow` | 4 | 7884 ms | 3690 Hz | 0.00 | 0.00 | 592 Hz |
| `cymbal:susCymb1_cresc_1.5s` | 1 | 8469 ms | 1253 Hz | 0.01 | 0.56 | 322 Hz |
| `cymbal:susCymb1_cresc_2s` | 1 | 8974 ms | 1088 Hz | 0.01 | 0.67 | 460 Hz |
| `cymbal:susCymb1_cresc_4s` | 1 | 9730 ms | 995 Hz | 0.01 | 0.63 | 325 Hz |
| `cymbal:susCymb1_cresc_7.5s` | 1 | 12489 ms | 652 Hz | 0.00 | 0.63 | 323 Hz |
| `cymbal:susCymb1_hit` | 4 | 10600 ms | 2076 Hz | 0.00 | 0.22 | 531 Hz |
| `cymbal:susCymb1_hit_bell` | 3 | 4427 ms | 6246 Hz | 0.00 | 0.04 | 906 Hz |
| `cymbal:susCymb1_hit_stick` | 3 | 6874 ms | 6796 Hz | 0.00 | 0.05 | 614 Hz |
| `cymbal:susCymb1_roll_nloop` | 3 | 29626 ms | 900 Hz | 0.00 | 0.69 | 330 Hz |
| `cymbal:susCymb1_roll_rel` | 3 | 4119 ms | 2570 Hz | 0.00 | 0.18 | 602 Hz |
| `cymbal:susCymb1_scrape` | 1 | 7051 ms | 9189 Hz | 0.00 | 0.00 | 454 Hz |
| `cymbal:susCymb2_bowed` | 3 | 14510 ms | 4619 Hz | 0.05 | 0.08 | 745 Hz |
| `cymbal:susCymb2_cresc_2.5s2` | 1 | 9371 ms | 1611 Hz | 0.01 | 0.11 | 814 Hz |
| `cymbal:susCymb2_cresc_4s` | 1 | 8534 ms | 1308 Hz | 0.26 | 0.47 | 228 Hz |
| `cymbal:susCymb2_cresc_7s` | 1 | 12058 ms | 1280 Hz | 0.08 | 0.21 | 439 Hz |
| `cymbal:susCymb2_hit` | 5 | 8823 ms | 1838 Hz | 0.00 | 0.02 | 597 Hz |
| `cymbal:susCymb2_hit_bell` | 2 | 3016 ms | 6090 Hz | 0.00 | 0.01 | 840 Hz |
| `cymbal:susCymb2_hit_stick` | 3 | 5839 ms | 7154 Hz | 0.00 | 0.01 | 563 Hz |
| `cymbal:susCymb2_roll_nloop` | 3 | 18238 ms | 2099 Hz | 0.01 | 0.60 | 412 Hz |
| `cymbal:susCymb2_roll_rel` | 3 | 5572 ms | 1735 Hz | 0.18 | 0.20 | 440 Hz |
| `cymbal:susCymb2_scrape` | 1 | 10436 ms | 9011 Hz | 0.00 | 0.00 | 1064 Hz |
| `darbuka:Darbuka_1_hit` | 4 | 766 ms | 1252 Hz | 0.94 | 0.98 | 144 Hz |
| `darbuka:Darbuka_2_hit` | 4 | 241 ms | 2144 Hz | 0.01 | 0.03 | 728 Hz |
| `darbuka:Darbuka_3_hit` | 4 | 348 ms | 1885 Hz | 0.03 | 0.08 | 144 Hz |
| `darbuka:Darbuka_4_hit` | 4 | 524 ms | 3362 Hz | 0.26 | 0.31 | 144 Hz |
| `darbuka:Darbuka_5_hit` | 4 | 514 ms | 3040 Hz | 0.33 | 0.56 | 144 Hz |
| `frame:HDrumL_Hand` | 1 | 912 ms | 5025 Hz | 0.52 | 0.54 | 90 Hz |
| `frame:HDrumL_Hit` | 4 | 1135 ms | 1518 Hz | 0.84 | 0.90 | 84 Hz |
| `frame:HDrumL_HitMuted` | 4 | 574 ms | 1862 Hz | 0.66 | 0.74 | 94 Hz |
| `frame:HDrumS_Hand` | 1 | 668 ms | 7099 Hz | 0.09 | 0.10 | 861 Hz |
| `frame:HDrumS_Hit` | 4 | 1114 ms | 1585 Hz | 0.47 | 0.74 | 132 Hz |
| `frame:HDrumS_HitMuted` | 4 | 490 ms | 1646 Hz | 0.28 | 0.56 | 327 Hz |
| `guiro:Guiro_Fast` | 1 | 527 ms | 5165 Hz | 0.00 | 0.06 | 272 Hz |
| `guiro:Guiro_Hit` | 2 | 418 ms | 5074 Hz | 0.00 | 0.12 | 274 Hz |
| `guiro:Guiro_Med` | 1 | 1108 ms | 4766 Hz | 0.00 | 0.06 | 399 Hz |
| `guiro:Guiro_Slow` | 1 | 1539 ms | 4186 Hz | 0.01 | 0.05 | 388 Hz |
| `guiro:guiro_long:legacy` | 3 | 665 ms | 3799 Hz | 0.00 | 0.04 | 403 Hz |
| `guiro:guiro_short:legacy` | 5 | 375 ms | 4151 Hz | 0.00 | 0.06 | 378 Hz |
| `guiro:guiro_superlong:legacy` | 1 | 976 ms | 3726 Hz | 0.01 | 0.22 | 312 Hz |
| `hihat:HiHat_Close` | 2 | 309 ms | 10642 Hz | 0.02 | 0.18 | 260 Hz |
| `hihat:HiHat_HitC` | 8 | 306 ms | 10420 Hz | 0.00 | 0.04 | 390 Hz |
| `hihat:HiHat_HitLoose` | 2 | 454 ms | 10577 Hz | 0.00 | 0.01 | 550 Hz |
| `hihat:HiHat_HitO` | 2 | 1630 ms | 9416 Hz | 0.00 | 0.00 | 508 Hz |
| `hihat:HiHat_HitOC` | 1 | 541 ms | 10156 Hz | 0.00 | 0.02 | 546 Hz |
| `kick:BDrumNew_hit` | 8 | 1080 ms | 403 Hz | 0.98 | 1.00 | 84 Hz |
| `kick:bassdrum_cresc_med` | 1 | 17353 ms | 819 Hz | 1.00 | 1.00 | 80 Hz |
| `kick:bassdrum_cresc_short` | 1 | 8702 ms | 1213 Hz | 1.00 | 1.00 | 82 Hz |
| `kick:bassdrum_hit` | 8 | 5569 ms | 642 Hz | 0.99 | 1.00 | 61 Hz |
| `kick:bassdrum_roll` | 4 | 12974 ms | 378 Hz | 0.99 | 1.00 | 81 Hz |
| `kick:bassdrum_roll_fast` | 4 | 10866 ms | 514 Hz | 1.00 | 1.00 | 82 Hz |
| `kick:bassdrum_roll_fast_rel` | 4 | 6994 ms | 366 Hz | 1.00 | 1.00 | 81 Hz |
| `kick:bassdrum_roll_rel` | 4 | 7017 ms | 261 Hz | 0.99 | 1.00 | 81 Hz |
| `kick:bassdrum_rub10` | 1 | 6496 ms | 1347 Hz | 0.97 | 1.00 | 69 Hz |
| `kick:bassdrum_rub12` | 1 | 3674 ms | 790 Hz | 0.98 | 1.00 | 79 Hz |
| `kick:bassdrum_rub2` | 1 | 7578 ms | 668 Hz | 1.00 | 1.00 | 82 Hz |
| `kick:bassdrum_rub7` | 1 | 3441 ms | 1194 Hz | 0.98 | 1.00 | 124 Hz |
| `shakerL:LShaker_Hit` | 2 | 348 ms | 7914 Hz | 0.00 | 0.00 | 1047 Hz |
| `shakerL:LShaker_Shake1D` | 2 | 406 ms | 7414 Hz | 0.00 | 0.00 | 1036 Hz |
| `shakerL:LShaker_Shake1U` | 2 | 530 ms | 6850 Hz | 0.00 | 0.00 | 634 Hz |
| `shakerS:ShakerDouble_Down` | 2 | 263 ms | 11539 Hz | 0.36 | 0.36 | 52 Hz |
| `shakerS:ShakerDouble_Up` | 2 | 146 ms | 10244 Hz | 0.54 | 0.55 | 59 Hz |
| `shakerS:ShakerHighFaster_Down` | 2 | 155 ms | 11957 Hz | 0.36 | 0.37 | 61 Hz |
| `shakerS:ShakerHighFaster_Up` | 2 | 161 ms | 12919 Hz | 0.13 | 0.13 | 63 Hz |
| `shakerS:ShakerLowFaster_Down` | 2 | 142 ms | 11246 Hz | 0.24 | 0.24 | 69 Hz |
| `shakerS:ShakerLowFaster_Up` | 2 | 94 ms | 12010 Hz | 0.06 | 0.06 | 54 Hz |
| `shakerS:Shaker_Roll_Fast` | 2 | 3468 ms | 11463 Hz | 0.20 | 0.20 | 99 Hz |
| `shakerS:Shaker_Slap` | 2 | 688 ms | 11350 Hz | 0.32 | 0.32 | 66 Hz |
| `slit:LogDrumHi_MedM` | 3 | 709 ms | 564 Hz | 0.90 | 0.95 | 155 Hz |
| `slit:LogDrumLo_MedM` | 3 | 455 ms | 897 Hz | 0.78 | 0.90 | 108 Hz |
| `snare:RopeSnare_hi_sn` | 8 | 1900 ms | 1762 Hz | 0.79 | 0.95 | 80 Hz |
| `snare:RopeSnare_low_ns` | 6 | 1463 ms | 1256 Hz | 0.69 | 0.98 | 58 Hz |
| `snare:RopeSnare_low_sn` | 6 | 2454 ms | 1560 Hz | 0.71 | 0.96 | 55 Hz |
| `snare:RopeSnare_low_tsn` | 8 | 1630 ms | 1604 Hz | 0.72 | 0.96 | 58 Hz |
| `snare:RopeSnare_sidestick` | 2 | 896 ms | 4768 Hz | 0.13 | 0.19 | 79 Hz |
| `snare:RopeSnare_stick` | 2 | 1040 ms | 5042 Hz | 0.06 | 0.11 | 50 Hz |
| `snare:Snare2_HitNS` | 8 | 391 ms | 843 Hz | 0.01 | 0.96 | 219 Hz |
| `snare:Snare2_HitSN` | 10 | 394 ms | 3342 Hz | 0.05 | 0.61 | 201 Hz |
| `snare:Snare2_rollNS` | 4 | 6090 ms | 965 Hz | 0.02 | 0.96 | 221 Hz |
| `snare:Snare2_rollSN` | 3 | 7555 ms | 3646 Hz | 0.04 | 0.64 | 202 Hz |
| `snare:Snare2_stick` | 2 | 771 ms | 4293 Hz | 0.01 | 0.01 | 72 Hz |
| `snare:Snare2_taps` | 2 | 1192 ms | 4726 Hz | 0.01 | 0.05 | 216 Hz |
| `snare:Snare3M_HitNS` | 6 | 466 ms | 946 Hz | 0.74 | 0.98 | 187 Hz |
| `snare:Snare3M_HitSN` | 8 | 436 ms | 3412 Hz | 0.48 | 0.91 | 192 Hz |
| `snare:Snare3M_Xstick` | 2 | 1066 ms | 3392 Hz | 0.08 | 0.39 | 622 Hz |
| `snare:Snare3M_rollNS` | 2 | 6440 ms | 868 Hz | 0.73 | 0.99 | 190 Hz |
| `snare:Snare3M_rollSN` | 2 | 6880 ms | 3982 Hz | 0.47 | 0.82 | 189 Hz |
| `snare:Snare3M_stick` | 2 | 842 ms | 4893 Hz | 0.00 | 0.00 | 73 Hz |
| `snare:Snare3M_taps` | 2 | 894 ms | 4828 Hz | 0.03 | 0.05 | 326 Hz |
| `snare:Snare4_HitSN` | 6 | 817 ms | 3602 Hz | 0.43 | 0.75 | 163 Hz |
| `snare:Snare4_Xstick` | 2 | 888 ms | 3714 Hz | 0.12 | 0.29 | 384 Hz |
| `snare:Snare4_rimshot` | 4 | 1231 ms | 3061 Hz | 0.07 | 0.24 | 434 Hz |
| `snare:Snare4_rollSN` | 3 | 8246 ms | 3913 Hz | 0.55 | 0.73 | 165 Hz |
| `snare:Snare4_stick` | 2 | 674 ms | 5169 Hz | 0.00 | 0.00 | 68 Hz |
| `snare:Snare4_taps` | 2 | 746 ms | 5312 Hz | 0.01 | 0.02 | 264 Hz |
| `tamb1:Tamb1_Hit` | 2 | 738 ms | 10264 Hz | 0.00 | 0.00 | 507 Hz |
| `tamb1:Tamb1_Roll` | 3 | 9164 ms | 10378 Hz | 0.00 | 0.00 | 112 Hz |
| `tamb1:Tamb1_Shake` | 2 | 388 ms | 10749 Hz | 0.00 | 0.00 | 571 Hz |
| `tamb2:Tamb2_Hit` | 2 | 358 ms | 10216 Hz | 0.00 | 0.00 | 66 Hz |
| `tamb2:Tamb2_Roll` | 3 | 8980 ms | 10987 Hz | 0.00 | 0.00 | 109 Hz |
| `tamb2:Tamb2_Shake` | 2 | 452 ms | 10400 Hz | 0.00 | 0.00 | 98 Hz |
| `tom:TomH_HitM` | 6 | 708 ms | 844 Hz | 0.56 | 0.91 | 110 Hz |
| `tom:TomH_HitS` | 6 | 806 ms | 1031 Hz | 0.55 | 0.90 | 110 Hz |
| `tom:TomH_RollM` | 2 | 8699 ms | 990 Hz | 0.60 | 0.92 | 108 Hz |
| `tom:TomH_RollS` | 2 | 9274 ms | 1246 Hz | 0.31 | 0.76 | 282 Hz |
| `tom:TomH_rimFLS` | 2 | 876 ms | 3377 Hz | 0.00 | 0.02 | 311 Hz |
| `tom:TomH_rimS` | 4 | 756 ms | 3534 Hz | 0.00 | 0.04 | 310 Hz |
| `tom:TomL_HitM` | 6 | 862 ms | 740 Hz | 0.73 | 0.93 | 92 Hz |
| `tom:TomL_HitS` | 6 | 854 ms | 1142 Hz | 0.67 | 0.91 | 92 Hz |
| `tom:TomL_RollM` | 2 | 8444 ms | 1172 Hz | 0.90 | 0.96 | 93 Hz |
| `tom:TomL_RollS` | 2 | 8105 ms | 1164 Hz | 0.82 | 0.93 | 92 Hz |
| `tom:TomL_rimFLS` | 2 | 1300 ms | 4062 Hz | 0.02 | 0.08 | 233 Hz |
| `tom:TomL_rimS` | 4 | 691 ms | 3746 Hz | 0.01 | 0.04 | 641 Hz |
| `woodblock:wood_click` | 7 | 262 ms | 2299 Hz | 0.00 | 0.00 | 1198 Hz |
| `woodblock:wood_click2` | 1 | 229 ms | 4390 Hz | 0.00 | 0.00 | 1079 Hz |
| `woodblock:wood_click3` | 2 | 248 ms | 3186 Hz | 0.00 | 0.00 | 1077 Hz |

## Limits of this evidence

- Simulated channel only. Real speakers, rooms, microphones and browser capture processing are measured by the hardware test (runbooks/Hardware channel test.md).
- Train and test takes come from the same VCSL sessions, instruments and microphones; real variety is wider.
- Pairwise confusion under 1% is estimated from a few hundred test sounds per stroke, so a pair at 0.5% and one at 1.5% are not reliably distinguished.
- The playback samples are fixed, so this is the easy case for the decoder; nothing here applies to a human playing.
