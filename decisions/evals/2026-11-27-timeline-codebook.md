# Scorecard — draft timeline codebook

> **Generated artifact** — produced by `uv run --project utils/timelines timelines-codebook --apply` on 2026-11-27. Written once, never hand-edited; re-running writes a new dated file.

Codebook version 0.1.0, 21 entries. Spec: [`specs/timelines/codebook.v0.json`](../../specs/timelines/codebook.v0.json).

## Codebook

| Code | Language | Family | Pulses | Pattern | Onsets | Kind | Origin | Nearest | Distance |
|---|---|---|---|---|---|---|---|---|---|
| `amh` | Amharic | Afroasiatic / Semitic | 8 | `x..x.x..` | 3 | generated | E(3,8) | `arb` | 4 |
| `arb` | Arabic | Afroasiatic / Semitic | 8 | `xx.xx.x.` | 5 | traditional | maqsum | `und` | 3 |
| `hau` | Hausa | Afroasiatic / Chadic | 8 | `xx..xx.x` | 5 | generated | near-E(5,8) | `arb` | 4 |
| `und` | Direct IPA (no language) | reserved | 8 | `x.x.x.x.` | 4 | reserved | reserved | `arb` | 3 |
| `cmn` | Mandarin | Sino-Tibetan | 9 | `xx..xx.x.` | 5 | generated | near-E(5,9) | `arb` | 4.375 |
| `jpn` | Japanese | Japonic | 9 | `x.xx.x..x` | 5 | generated | near-E(5,9) | `fon` | 3.66667 |
| `tur` | Turkish | Turkic | 9 | `x.x.x.x..` | 4 | traditional | aksak | `amh` | 4.375 |
| `ewe` | Ewe | Niger-Congo / Kwa (Gbe) | 12 | `x.x.xx.x.x.x` | 7 | traditional | standard | `fon` | 2 |
| `fon` | Fon | Niger-Congo / Kwa (Gbe) | 12 | `x.xx.x.x.x.x` | 7 | derived | standard displaced | `ewe` | 2 |
| `kon` | Kikongo | Niger-Congo / Bantu | 12 | `x.x..x.x..x.` | 5 | generated | E(5,12) | `ewe` | 4 |
| `swh` | Swahili | Niger-Congo / Bantu | 12 | `x..x..x.x..x` | 5 | generated | near-E(5,12) | `jpn` | 3.66667 |
| `twi` | Twi | Niger-Congo / Kwa (Akan) | 12 | `xx..x.x..x..` | 5 | generated | near-E(5,12) | `zul` | 4 |
| `yor` | Yorùbá | Niger-Congo / Volta-Niger | 12 | `xx.x.x.xx.x.` | 7 | derived | standard rotation | `kon` | 4 |
| `zul` | Zulu | Niger-Congo / Bantu | 12 | `xx.x.xx..xx.` | 7 | generated | near-E(7,12) | `yor` | 4 |
| `eng` | English | Indo-European / Germanic | 16 | `x.x..x.x.x...xx.` | 7 | generated | near-E(7,16) | `fra` | 6 |
| `fra` | French | Indo-European / Romance | 16 | `x.x.x.x..x.x.x..` | 7 | generated | E(7,16) | `por` | 6 |
| `hin` | Hindi | Indo-European / Indo-Aryan | 16 | `x...x.......x...` | 3 | derived | tintal | `spa` | 4 |
| `lin` | Lingala | Niger-Congo / Bantu | 16 | `x..x..x...xx....` | 5 | traditional | soukous | `spa` | 2 |
| `por` | Portuguese | Indo-European / Romance | 16 | `x..x..x...x..x..` | 5 | traditional | bossa | `spa` | 2 |
| `rus` | Russian | Indo-European / Slavic | 16 | `x..x.x.x.x..x..x` | 7 | generated | near-E(7,16) | `hau` | 5 |
| `spa` | Spanish | Indo-European / Romance | 16 | `x..x..x...x.x...` | 5 | traditional | son | `por` | 2 |

## Distance summary

| Measure | Value |
|---|---|
| Minimum same-meter distance (rotation-sensitive) | 2 |
| Pairs at that minimum | `ewe`–`fon`, `por`–`lin`, `spa`–`lin`, `spa`–`por` |
| Minimum cross-meter distance (tiled, per longer cycle) | 3.66667 |
| Minimum same-meter distance if the downbeat is lost (rotation-invariant) | 0 |
| Pairs that are rotations of each other | `ewe`–`yor` |

### 8-pulse group, rotation-sensitive Hamming distance

| | `amh` | `arb` | `hau` | `und` |
|---|---|---|---|---|
| `amh` | — | 4 | 4 | 5 |
| `arb` | 4 | — | 4 | 3 |
| `hau` | 4 | 4 | — | 5 |
| `und` | 5 | 3 | 5 | — |

### 9-pulse group, rotation-sensitive Hamming distance

| | `cmn` | `jpn` | `tur` |
|---|---|---|---|
| `cmn` | — | 6 | 5 |
| `jpn` | 6 | — | 5 |
| `tur` | 5 | 5 | — |

### 12-pulse group, rotation-sensitive Hamming distance

| | `ewe` | `fon` | `kon` | `swh` | `twi` | `yor` | `zul` |
|---|---|---|---|---|---|---|---|
| `ewe` | — | 2 | 4 | 8 | 6 | 8 | 8 |
| `fon` | 2 | — | 4 | 6 | 8 | 6 | 6 |
| `kon` | 4 | 4 | — | 8 | 8 | 4 | 6 |
| `swh` | 8 | 6 | 8 | — | 6 | 6 | 6 |
| `twi` | 6 | 8 | 8 | 6 | — | 8 | 4 |
| `yor` | 8 | 6 | 4 | 6 | 8 | — | 4 |
| `zul` | 8 | 6 | 6 | 6 | 4 | 4 | — |

### 16-pulse group, rotation-sensitive Hamming distance

| | `eng` | `fra` | `hin` | `lin` | `por` | `rus` | `spa` |
|---|---|---|---|---|---|---|---|
| `eng` | — | 6 | 8 | 10 | 8 | 6 | 10 |
| `fra` | 6 | — | 6 | 6 | 6 | 10 | 8 |
| `hin` | 8 | 6 | — | 6 | 6 | 6 | 4 |
| `lin` | 10 | 6 | 6 | — | 2 | 8 | 2 |
| `por` | 8 | 6 | 6 | 2 | — | 8 | 2 |
| `rus` | 6 | 10 | 6 | 8 | 8 | — | 6 |
| `spa` | 10 | 8 | 4 | 2 | 2 | 6 | — |

## Traditional patterns catalogued

| Key | Name | Pattern | Pulses | Context | Used |
|---|---|---|---|---|---|
| `standard` | Standard pattern (seven-stroke bell) | `x.x.xx.x.x.x` | 12 | mixed | yes |
| `son` | Son clave (3-2) | `x..x..x...x.x...` | 16 | secular | yes |
| `rumba` | Rumba clave (3-2) | `x..x...x..x.x...` | 16 | secular | no |
| `bossa` | Bossa nova clave | `x..x..x...x..x..` | 16 | secular | yes |
| `soukous` | Soukous clave | `x..x..x...xx....` | 16 | secular | yes |
| `gahu` | Gahu bell | `x..x..x...x...x.` | 16 | secular | no |
| `shiko` | Shiko clave | `x...x.x...x.x...` | 16 | secular | no |
| `tresillo` | Tresillo | `x..x..x.` | 8 | secular | no |
| `maqsum` | Maqsum (iqa') | `xx.xx.x.` | 8 | secular | yes |
| `aksak` | Aksak usul (2+2+2+3) | `x.x.x.x..` | 9 | secular | yes |
| `solea` | Soleá compás accents | `..x..x.x.x.x` | 12 | secular | no |
| `tintal` | Tintal clap structure | `x...x.......x...` | 16 | not-a-timeline | yes |
