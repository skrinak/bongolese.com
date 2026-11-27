# Scorecard — stroke separability and clave coexistence (simulated channel)

> **Generated artifact** — produced by `uv run --project utils/strokelab python -m strokelab.experiment --families bongo,conga,darbuka,frame,cajon,slit` on 2026-11-27. Written once, never
> hand-edited; re-running writes a new dated file.

Run time 4.8 min · seed 20261127 · full run · 240 VCSL files · 24 candidate data strokes restricted to the families bongo, conga, darbuka, frame, cajon, slit · claves held out for the timeline.

## Method

- Each test sound comes from a VCSL take the model never trained on (two folds split by take; near-identical takes kept together).
- Every example is rendered at the operating rate: a previous stroke 125 ms ±15 ms earlier (85% of examples), random velocity, ±2 ms onset-estimate jitter.
- Channel: resonant speaker high-pass (300, 500 or 800 Hz ±10%), low-pass 8–12 kHz, soft clipping; synthetic room (RT60 0.2–0.8 s, DRR 0–12 dB); pink or babble noise; mic high-pass 80–150 Hz; random gain; 16-bit; 30% of examples through Opus 16/24 kbps or AAC 32/48 kbps (all of them in `air20-codec`).
- Features: 40-band log-mel, 50, 100 ms windows from 5 ms before the onset, gain-normalised.
- Training: 150 renders per stroke per fold under a mixed channel; testing: 100 per stroke per fold per condition.

## Model comparison (all candidates)

| Model | Window | digital | air30 | air20 | air10 | air20-codec | air20-hp300 | air20-hp800 |
|---|---|---|---|---|---|---|---|---|
| logreg | 50 ms | 0.661 | 0.654 | 0.661 | 0.622 | 0.630 | 0.682 | 0.657 |
| logreg | 100 ms | 0.679 | 0.683 | 0.705 | 0.649 | 0.666 | 0.715 | 0.686 |
| mlp | 50 ms | 0.718 | 0.646 | 0.655 | 0.610 | 0.623 | 0.675 | 0.644 |
| mlp | 100 ms | 0.740 | 0.657 | 0.677 | 0.630 | 0.647 | 0.698 | 0.640 |

Nearest-template baseline (one calibration render per stroke per session, same channel; 100 ms window): digital 0.497, air20 0.398, air10 0.383.

Chosen model for selection: **logreg@100**.

## Selected stroke sets

Selection condition `air20` (20 dB SNR, mixed speakers and rooms, 30% codec). Largest set with every pairwise confusion under 1% (restricted-posterior estimate): **3 strokes**.

### 16 strokes

Members: `bongo:BongoH_HitMuted1`, `bongo:BongoL_HitMuted2`, `cajon:Cajon_hit1`, `cajon:Cajon_hit3`, `conga:Quinto_HitFM1`, `conga:Quinto_HitN`, `conga:Tumba_HitN`, `darbuka:Darbuka_1_hit`, `darbuka:Darbuka_2_hit`, `darbuka:Darbuka_3_hit`, `darbuka:Darbuka_4_hit`, `darbuka:Darbuka_5_hit`, `frame:HDrumL_HitMuted`, `frame:HDrumS_Hit`, `slit:LogDrumHi_MedM`, `slit:LogDrumLo_MedM`

Median share of energy below 400 Hz across members: 0.82. Members with more than half their energy below 400 Hz: 12.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.8456 | 0.2250 | conga:Quinto_HitFM1 → darbuka:Darbuka_1_hit 0.225; darbuka:Darbuka_3_hit → darbuka:Darbuka_1_hit 0.225; darbuka:Darbuka_1_hit → conga:Quinto_HitN 0.215 | 0.9806 | 0.0200 | 3200 |
| air30 | 0.8703 | 0.1300 | slit:LogDrumLo_MedM → slit:LogDrumHi_MedM 0.130; conga:Quinto_HitFM1 → bongo:BongoH_HitMuted1 0.100; darbuka:Darbuka_1_hit → darbuka:Darbuka_3_hit 0.095 | 0.9697 | 0.0300 | 3200 |
| air20 | 0.8641 | 0.1850 | slit:LogDrumLo_MedM → slit:LogDrumHi_MedM 0.185; frame:HDrumL_HitMuted → frame:HDrumS_Hit 0.100; darbuka:Darbuka_1_hit → darbuka:Darbuka_3_hit 0.095 | 0.9681 | 0.0300 | 3200 |
| air10 | 0.8275 | 0.1450 | slit:LogDrumLo_MedM → slit:LogDrumHi_MedM 0.145; conga:Quinto_HitN → conga:Tumba_HitN 0.130; darbuka:Darbuka_1_hit → slit:LogDrumHi_MedM 0.125 | 0.9609 | 0.0350 | 3200 |
| air20-codec | 0.8422 | 0.1500 | frame:HDrumL_HitMuted → frame:HDrumS_Hit 0.150; slit:LogDrumLo_MedM → slit:LogDrumHi_MedM 0.125; conga:Tumba_HitN → conga:Quinto_HitN 0.110 | 0.9694 | 0.0200 | 3200 |
| air20-hp300 | 0.8712 | 0.1550 | slit:LogDrumLo_MedM → slit:LogDrumHi_MedM 0.155; conga:Tumba_HitN → conga:Quinto_HitN 0.125; darbuka:Darbuka_1_hit → conga:Tumba_HitN 0.110 | 0.9734 | 0.0250 | 3200 |
| air20-hp800 | 0.8406 | 0.2150 | darbuka:Darbuka_1_hit → darbuka:Darbuka_3_hit 0.215; frame:HDrumS_Hit → frame:HDrumL_HitMuted 0.145; darbuka:Darbuka_1_hit → darbuka:Darbuka_2_hit 0.130 | 0.9594 | 0.0350 | 3200 |

### 12 strokes

Members: `bongo:BongoH_HitMuted1`, `bongo:BongoL_Hit1`, `cajon:Cajon_hit2`, `conga:Quinto_HitN`, `conga:Tumba_HitN`, `darbuka:Darbuka_2_hit`, `darbuka:Darbuka_3_hit`, `darbuka:Darbuka_4_hit`, `darbuka:Darbuka_5_hit`, `frame:HDrumL_HitMuted`, `frame:HDrumS_Hit`, `slit:LogDrumLo_MedM`

Median share of energy below 400 Hz across members: 0.74. Members with more than half their energy below 400 Hz: 8.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.9000 | 0.2400 | frame:HDrumS_Hit → conga:Tumba_HitN 0.240; frame:HDrumL_HitMuted → conga:Tumba_HitN 0.230; frame:HDrumL_HitMuted → slit:LogDrumLo_MedM 0.130 | 0.9821 | 0.0450 | 2400 |
| air30 | 0.9208 | 0.0850 | conga:Tumba_HitN → conga:Quinto_HitN 0.085; frame:HDrumL_HitMuted → frame:HDrumS_Hit 0.070; bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.065 | 0.9813 | 0.0150 | 2400 |
| air20 | 0.9171 | 0.0800 | conga:Tumba_HitN → conga:Quinto_HitN 0.080; frame:HDrumS_Hit → frame:HDrumL_HitMuted 0.060; bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.050 | 0.9817 | 0.0350 | 2400 |
| air10 | 0.8775 | 0.1450 | conga:Tumba_HitN → conga:Quinto_HitN 0.145; conga:Quinto_HitN → conga:Tumba_HitN 0.115; bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.080 | 0.9712 | 0.0250 | 2400 |
| air20-codec | 0.9037 | 0.1250 | conga:Tumba_HitN → conga:Quinto_HitN 0.125; frame:HDrumL_HitMuted → slit:LogDrumLo_MedM 0.090; frame:HDrumS_Hit → frame:HDrumL_HitMuted 0.050 | 0.9750 | 0.0200 | 2400 |
| air20-hp300 | 0.9287 | 0.1350 | conga:Tumba_HitN → conga:Quinto_HitN 0.135; frame:HDrumS_Hit → conga:Quinto_HitN 0.055; frame:HDrumL_HitMuted → bongo:BongoL_Hit1 0.045 | 0.9837 | 0.0350 | 2400 |
| air20-hp800 | 0.9096 | 0.0850 | conga:Quinto_HitN → conga:Tumba_HitN 0.085; conga:Tumba_HitN → conga:Quinto_HitN 0.070; frame:HDrumS_Hit → frame:HDrumL_HitMuted 0.065 | 0.9750 | 0.0300 | 2400 |

### 8 strokes

Members: `bongo:BongoH_HitMuted1`, `bongo:BongoL_Hit1`, `cajon:Cajon_hit2`, `darbuka:Darbuka_2_hit`, `darbuka:Darbuka_3_hit`, `darbuka:Darbuka_5_hit`, `frame:HDrumS_Hit`, `slit:LogDrumHi_MedM`

Median share of energy below 400 Hz across members: 0.65. Members with more than half their energy below 400 Hz: 5.

Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.

| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |
|---|---|---|---|---|---|---|
| digital | 0.9562 | 0.1300 | darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.130; frame:HDrumS_Hit → bongo:BongoL_Hit1 0.080; frame:HDrumS_Hit → cajon:Cajon_hit2 0.025 | 0.9925 | 0.0200 | 1600 |
| air30 | 0.9612 | 0.0450 | darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.045; bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.045; cajon:Cajon_hit2 → darbuka:Darbuka_3_hit 0.020 | 0.9812 | 0.0200 | 1600 |
| air20 | 0.9481 | 0.0700 | bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.070; darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.065; bongo:BongoL_Hit1 → frame:HDrumS_Hit 0.035 | 0.9844 | 0.0150 | 1600 |
| air10 | 0.9387 | 0.0650 | bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.065; darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.050; bongo:BongoL_Hit1 → frame:HDrumS_Hit 0.050 | 0.9712 | 0.0300 | 1600 |
| air20-codec | 0.9563 | 0.0350 | bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.035; bongo:BongoL_Hit1 → frame:HDrumS_Hit 0.035; darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.035 | 0.9800 | 0.0300 | 1600 |
| air20-hp300 | 0.9806 | 0.0400 | darbuka:Darbuka_5_hit → cajon:Cajon_hit2 0.040; darbuka:Darbuka_2_hit → bongo:BongoL_Hit1 0.025; frame:HDrumS_Hit → bongo:BongoL_Hit1 0.025 | 0.9906 | 0.0150 | 1600 |
| air20-hp800 | 0.9337 | 0.0700 | bongo:BongoL_Hit1 → bongo:BongoH_HitMuted1 0.070; bongo:BongoL_Hit1 → frame:HDrumS_Hit 0.050; bongo:BongoL_Hit1 → cajon:Cajon_hit2 0.045 | 0.9812 | 0.0350 | 1600 |

## Per-stroke accuracy, all candidates

Chosen model, `air20`, held-out takes, all 24 candidates competing. Low scores mostly mean a near-twin exists in the pool, not that the stroke is unusable.

| Stroke | Accuracy | Most often mistaken for |
|---|---|---|
| `darbuka:Darbuka_2_hit` | 0.990 | `darbuka:Darbuka_1_hit` |
| `slit:LogDrumHi_MedM` | 0.935 | `slit:LogDrumLo_MedM` |
| `cajon:Cajon_hit1` | 0.930 | `darbuka:Darbuka_3_hit` |
| `darbuka:Darbuka_3_hit` | 0.915 | `darbuka:Darbuka_1_hit` |
| `conga:Quinto_HitN` | 0.885 | `conga:Conga_HitN` |
| `darbuka:Darbuka_4_hit` | 0.885 | `darbuka:Darbuka_1_hit` |
| `darbuka:Darbuka_5_hit` | 0.885 | `cajon:Cajon_hit3` |
| `slit:LogDrumLo_MedM` | 0.780 | `slit:LogDrumHi_MedM` |
| `bongo:BongoL_Hit1` | 0.775 | `bongo:BongoL_HitMuted2` |
| `bongo:BongoL_HitMuted2` | 0.760 | `bongo:BongoL_Hit1` |
| `bongo:BongoH_HitMuted1` | 0.720 | `bongo:BongoH_Hit1` |
| `cajon:Cajon_hit3` | 0.685 | `cajon:Cajon_hit2` |
| `frame:HDrumL_HitMuted` | 0.675 | `frame:HDrumS_HitMuted` |
| `cajon:Cajon_hit2` | 0.645 | `cajon:Cajon_hit3` |
| `conga:Tumba_HitN` | 0.640 | `conga:Conga_HitN` |
| `bongo:BongoH_Hit1` | 0.620 | `bongo:BongoH_HitMuted1` |
| `conga:Conga_HitN` | 0.615 | `conga:Tumba_HitN` |
| `conga:Quinto_HitFM1` | 0.610 | `conga:Conga_HitFM` |
| `frame:HDrumL_Hit` | 0.605 | `frame:HDrumS_Hit` |
| `frame:HDrumS_Hit` | 0.590 | `frame:HDrumL_Hit` |
| `darbuka:Darbuka_1_hit` | 0.560 | `conga:Conga_HitN` |
| `conga:Tumba_HitFM` | 0.510 | `conga:Conga_HitFM` |
| `conga:Conga_HitFM` | 0.415 | `conga:Quinto_HitFM1` |
| `frame:HDrumS_HitMuted` | 0.285 | `frame:HDrumS_Hit` |

## Clave timeline coexistence

Son clave (slots 0, 3, 6, 10, 12 of 16) over the 16-stroke set. `reserved`: data strokes never fall on clave slots; `overlay`: data strokes on every slot, claves on top. Claves played at 0 dB or −6 dB relative to data strokes. Detector: logistic regression on the 50 ms window at each slot. `cycle exact` = every one of 16 slot decisions in a cycle right.

| Mode | Clave level | Condition | Hit rate | False alarms | Cycle exact | Data acc. on clave slots | Data acc. elsewhere |
|---|---|---|---|---|---|---|---|
| reserved | +0dB | digital | 0.9980 | 0.0000 | 0.990 | — | 0.826 |
| reserved | +0dB | air30 | 0.9960 | 0.0009 | 0.970 | — | 0.828 |
| reserved | +0dB | air20 | 0.9940 | 0.0000 | 0.970 | — | 0.829 |
| reserved | +0dB | air10 | 0.9700 | 0.0000 | 0.860 | — | 0.785 |
| reserved | +0dB | air20-codec | 0.9940 | 0.0000 | 0.970 | — | 0.811 |
| reserved | -6dB | digital | 1.0000 | 0.0000 | 1.000 | — | 0.831 |
| reserved | -6dB | air30 | 0.9960 | 0.0009 | 0.970 | — | 0.834 |
| reserved | -6dB | air20 | 0.9880 | 0.0000 | 0.940 | — | 0.837 |
| reserved | -6dB | air10 | 0.9560 | 0.0000 | 0.800 | — | 0.804 |
| reserved | -6dB | air20-codec | 0.9860 | 0.0000 | 0.940 | — | 0.829 |
| overlay | +0dB | digital | 0.9580 | 0.0009 | 0.810 | 0.806 | 0.866 |
| overlay | +0dB | air30 | 0.9740 | 0.0045 | 0.840 | 0.706 | 0.862 |
| overlay | +0dB | air20 | 0.9660 | 0.0027 | 0.830 | 0.692 | 0.854 |
| overlay | +0dB | air10 | 0.9260 | 0.0009 | 0.710 | 0.644 | 0.800 |
| overlay | +0dB | air20-codec | 0.9440 | 0.0018 | 0.730 | 0.678 | 0.808 |
| overlay | -6dB | digital | 0.9500 | 0.0036 | 0.750 | 0.840 | 0.861 |
| overlay | -6dB | air30 | 0.9620 | 0.0064 | 0.770 | 0.752 | 0.881 |
| overlay | -6dB | air20 | 0.9600 | 0.0064 | 0.780 | 0.750 | 0.865 |
| overlay | -6dB | air10 | 0.9200 | 0.0018 | 0.660 | 0.698 | 0.811 |
| overlay | -6dB | air20-codec | 0.9180 | 0.0055 | 0.590 | 0.748 | 0.829 |

## Samples

Excluded from candidates: `bongo:BongoH_Roll` (sustained gesture, decays in 2.6 s and would mask the following strokes), `bongo:BongoL_Roll` (sustained gesture, decays in 2.2 s and would mask the following strokes), `frame:HDrumL_Hand` (fewer than two usable takes), `frame:HDrumS_Hand` (fewer than two usable takes), `guiro:Guiro_Fast` (fewer than two usable takes), `guiro:Guiro_Med` (fewer than two usable takes), `guiro:Guiro_Slow` (fewer than two usable takes), `guiro:guiro_superlong:legacy` (fewer than two usable takes), `shakerS:Shaker_Roll_Fast` (sustained gesture, decays in 3.5 s and would mask the following strokes), `tamb1:Tamb1_Roll` (sustained gesture, decays in 9.2 s and would mask the following strokes), `tamb2:Tamb2_Roll` (sustained gesture, decays in 9.0 s and would mask the following strokes), `woodblock:wood_click2` (fewer than two usable takes).

Near-identical takes (correlation ≥ 0.995, kept in one fold): `Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr1.wav` ≈ `Idiophones/Struck Idiophones/Woodblock/wood_click_pp_rr2.wav` (0.9955); `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl1_rr1.wav` ≈ `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl1_rr2.wav` (0.9966).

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
- `Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Roll_v1_rr1_Mid.wav`: 669.9 ms leading silence
- `Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Shake_rr1_Mid.wav`: 122.0 ms leading silence
- `Membranophones/Struck Membranophones/Conga/Tumba_HitN_v1_rr1_Sum.wav`: near-silent: peak -57.8 dBFS
- `Membranophones/Struck Membranophones/Darbuka/Darbuka_1_hit_vl2_rr2.wav`: 2 clipped samples
- `Membranophones/Struck Membranophones/Frame Drum/HDrumL_Hand_rr1_Sum.wav`: near-silent: peak -56.0 dBFS
- `Membranophones/Struck Membranophones/Frame Drum/HDrumS_Hand_v1_rr1_Sum.wav`: near-silent: peak -60.5 dBFS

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
| `tamb1:Tamb1_Hit` | 2 | 738 ms | 10264 Hz | 0.00 | 0.00 | 507 Hz |
| `tamb1:Tamb1_Roll` | 3 | 9164 ms | 10378 Hz | 0.00 | 0.00 | 112 Hz |
| `tamb1:Tamb1_Shake` | 2 | 388 ms | 10749 Hz | 0.00 | 0.00 | 571 Hz |
| `tamb2:Tamb2_Hit` | 2 | 358 ms | 10216 Hz | 0.00 | 0.00 | 66 Hz |
| `tamb2:Tamb2_Roll` | 3 | 8980 ms | 10987 Hz | 0.00 | 0.00 | 109 Hz |
| `tamb2:Tamb2_Shake` | 2 | 452 ms | 10400 Hz | 0.00 | 0.00 | 98 Hz |
| `woodblock:wood_click` | 7 | 262 ms | 2299 Hz | 0.00 | 0.00 | 1198 Hz |
| `woodblock:wood_click2` | 1 | 229 ms | 4390 Hz | 0.00 | 0.00 | 1079 Hz |
| `woodblock:wood_click3` | 2 | 248 ms | 3186 Hz | 0.00 | 0.00 | 1077 Hz |

## Limits of this evidence

- Simulated channel only. Real speakers, rooms, microphones and browser capture processing are measured by the hardware test (runbooks/Hardware channel test.md).
- Train and test takes come from the same VCSL sessions, instruments and microphones; real variety is wider.
- Pairwise confusion under 1% is estimated from a few hundred test sounds per stroke, so a pair at 0.5% and one at 1.5% are not reliably distinguished.
- The playback samples are fixed, so this is the easy case for the decoder; nothing here applies to a human playing.
