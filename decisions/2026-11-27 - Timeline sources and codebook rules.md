# Timeline sources and codebook rules

> **Status:** Proposed
> **Pairs-with:** 2026-11-27 - M0 research spikes.md

Spike S3 of M0. It grounded PRD sections 2.9 and 4.9 in sources, drafted the language timeline
codebook, and checked the browser-audio item marked **[verify]** in PRD section 2.7. Evidence:
[`decisions/evals/2026-11-27-timeline-codebook.md`](evals/2026-11-27-timeline-codebook.md).
Machine-readable draft: [`specs/timelines/codebook.v0.json`](../specs/timelines/codebook.v0.json),
built by [`utils/timelines/`](../utils/timelines/).

## Context

The PRD proposed that each language play over its own meter and clave-style timeline, so the language
is heard in the rhythm before any phoneme is decoded. Its supporting facts came from Wikipedia and a
Wikipedia talk page, and it had no codebook, no distance rule that could be checked, and no list of
patterns to avoid.

## What the sources showed

### Traditional timelines

| Pattern | Box notation | Pulses | Tradition | Instrument | Context | Sources |
|---|---|---|---|---|---|---|
| Standard pattern | `x.x.xx.x.x.x` | 12 | Ewe Agbekor and Agbadza; common in Yorùbá music; in Cuba the bembé bell and the bell of Congo-derived palo | gankogui, agogo, guataca | Mixed: secular in Ewe use today; religious in bembé and palo | Agawu 2006; Leake; Toussaint 2005; Wikipedia *Bell pattern*, *Agbekor* |
| Son clave | `x..x..x...x.x...` | 16 | Cuban son; the same pattern is the Ga kpanlogo bell in Ghana | claves; nono bell | Secular | Toussaint (clave); CUNY timelines paper; Wikipedia *Clave*, *Kpanlogo* |
| Rumba clave | `x..x...x..x.x...` | 16 | Cuban rumba | claves | Secular | Toussaint (clave); Wikipedia *Clave* |
| Bossa nova clave | `x..x..x...x..x..` | 16 | Brazilian bossa nova | rim click, claves | Secular | Toussaint (clave) |
| Soukous clave | `x..x..x...xx....` | 16 | Congolese soukous, sung mainly in Lingala | claves, rim | Secular | Toussaint (clave) |
| Gahu bell | `x..x..x...x...x.` | 16 | Ewe gahu, a recreational dance (Locke, *Drum Gahu*) | gankogui | Secular | Toussaint (clave); CUNY timelines paper |
| Shiko | `x...x.x...x.x...` | 16 | Listed by Toussaint; origin not confirmed | bell or claves | Secular | Toussaint (clave) |
| Tresillo | `x..x..x.` | 8 | Sub-Saharan Africa and the Afro-Atlantic diaspora | claves, bell, bass | Secular | Toussaint 2005 |
| Maqsum | `xx.xx.x.` | 8 | Arabic music (Levant, Egypt, Gulf); dum and tek merged | darbuka, riq | Secular | Maqam World; Organology |
| Aksak | `x.x.x.x..` | 9 | Turkish usul, 2+2+2+3 | darbuka, def, davul | Secular | Wikipedia *Rhythm in Turkish music*; TDV; Toussaint 2005 |
| Soleá accents | `..x..x.x.x.x` | 12 | Andalusian flamenco | palmas, guitar | Secular | Moore (UCSD) |
| Tintal claps | `x...x.......x...` | 16 | Hindustani classical music | hand claps (tali), wave (khali) on 9 | A counted cycle, not a played timeline | Wikipedia *Teental*; NIOS |

Found but not transcribed: the Akan Kete dawuro bell is analysed as a 12-pulse pattern (Brandeis
study) and Adowa uses two dawuro bells, but no notation was retrieved. Manding djembe bell parts
(kenkeni and dununba bells for Kuku and Soli) exist only in practitioner transcriptions that differ
from one another. Partido alto, candomblé agogô parts, and the Arará and Makuta bells were not found
in notation.

### Corrections to the PRD

- **The standard pattern, son clave and rumba clave in PRD 2.9 are correct** as written.
- **The Cuban attributions held only partly.** Palo use of the standard pattern is stated in the main
  text of Wikipedia's *Bell pattern* article, and bembé use comes from Leake. The Arará attribution
  still rests only on a talk-page list. All three contexts are religious, so the codebook does not
  use them either way.
- **Son clave is not only Cuban.** It is identical to the Ga kpanlogo bell in Ghana, and Ewe gahu
  uses a close relative.
- **Toussaint's six 16-pulse claves (shiko, son, soukous, rumba, bossa nova, gahu) each differ from
  son clave by exactly one moved stroke.** Traditional 16-pulse claves therefore sit at a Hamming
  distance of 2 from each other, the lowest value the codebook rule allows.
- **Not every tradition has a timeline.** A tala is a counted cycle, not a played ostinato, so
  "traditional timeline" in PRD 4.9 is too narrow a category for Hindi. The tintal claps were used
  as a derived pattern.
- **"Over forty" Euclidean timelines is supported** by Demaine et al. 2009.

## Decision

The draft codebook (version 0.1.0) followed these rules:

1. **Downbeat:** every pattern has an onset on pulse 0, which the call marks.
2. **Traditional patterns** were used only where the language's own tradition documents one and the
   context is secular: Ewe (standard pattern), Spanish (son clave), Portuguese (bossa nova), Lingala
   (soukous), Arabic (maqsum) and Turkish (aksak).
3. **Derived patterns** covered languages that share a traditional pattern or have a tradition that
   is not a timeline: Yorùbá (another rotation of the standard pattern), Fon (the standard pattern
   with one stroke displaced) and Hindi (tintal claps).
4. **Generated patterns** covered everything else, chosen greedily from Euclidean and near-Euclidean
   candidates to maximise distance to every entry already placed. A generated pattern also had to
   stay at least 2 from every same-meter entry under every rotation.
5. **Distance:** at least 2 in Hamming distance between onset sets, rotation-sensitive. Across meters,
   both patterns were tiled to their common cycle and the difference scaled to the longer cycle.
6. **Meter by family:** 16 pulses for Indo-European; 12 for Niger-Congo (Kwa, Volta-Niger, Bantu);
   8 for Afroasiatic; 9 for Turkic, Sino-Tibetan and Japonic. Lingala was the one exception, in 16,
   because its soukous tradition is documented in 16.
7. **Neutral:** direct IPA input, with no language, used the reserved pattern `x.x.x.x.` in 8 pulses.

| Meter | Languages and patterns |
|---|---|
| 8 | Arabic `xx.xx.x.` · Amharic `x..x.x..` · Hausa `xx..xx.x` · neutral `x.x.x.x.` |
| 9 | Turkish `x.x.x.x..` · Mandarin `xx..xx.x.` · Japanese `x.xx.x..x` |
| 12 | Ewe `x.x.xx.x.x.x` · Yorùbá `xx.x.x.xx.x.` · Fon `x.xx.x.x.x.x` · Twi `xx..x.x..x..` · Swahili `x..x..x.x..x` · Kikongo `x.x..x.x..x.` · Zulu `xx.x.xx..xx.` |
| 16 | Spanish `x..x..x...x.x...` · Portuguese `x..x..x...x..x..` · Lingala `x..x..x...xx....` · Hindi `x...x.......x...` · English `x.x..x.x.x...xx.` · French `x.x.x.x..x.x.x..` · Russian `x..x.x.x.x..x..x` |

The minimum distance achieved was 2, reached only by pairs that tradition forced together:
Ewe–Fon, and the Spanish, Portuguese and Lingala claves. Every generated pattern sat at least 4 from
its nearest same-meter neighbour, and the closest cross-meter pair was 3.7 apart. Ewe and Yorùbá are
rotations of each other by design, so those two depend on the call to mark the downbeat.

## Alternatives considered

**Traditional patterns only.** Rejected: most of the 20 launch languages have no documented
timeline, and several that do share one.

**Generated patterns only.** Rejected: it would discard the musical grounding that is the reason for
the feature, and it would make Bongolese's rhythms unrelated to the traditions it credits.

**A minimum distance of 3.** Rejected for now: no traditional 16-pulse clave pair reaches 3, so the
rule would exclude son clave, bossa nova and soukous. The decoder votes across repeated cycles
instead, which the PRD already requires.

## Cultural care

- **Excluded outright:** rhythms of consecrated batá drums (añá, fundamento), which belong to Lucumí
  worship and are restricted to initiated drummers; Cuban bembé, Arará and palo rhythms, which belong
  to religious ceremony; candomblé agogô parts, for the same reason.
- **Used with caution:** the standard pattern carries the history of Agbekor, a former war dance
  still performed at funerals. It is used for Ewe in its secular form only, and no religious or
  ceremonial name is attached to it in the product.
- **Not claimed:** Bongolese does not reproduce any tradition's drum speech. A pattern assigned to a
  language is a label, and the product should say so.
- **Who to consult before launch:** an Ewe and a Ga drummer or ethnomusicologist on the standard
  pattern, gahu and kpanlogo; a Yorùbá practitioner on whether a rotated standard pattern is
  acceptable for Yorùbá; a Lucumí or Afro-Cuban religious practitioner to confirm the exclusions; a
  Congolese musician on soukous for Lingala; a Hindustani musician on the use of tintal claps; and
  speakers of each language whose pattern was generated, through the listening tests.

## Browser audio constraints

| Browser | What was found | Status |
|---|---|---|
| Chrome | Recognises `echoCancellation`, `noiseSuppression` and `autoGainControl`. Chromium issue 327472528 reports processing still applied with all three set to `false`, linked to system-wide echo cancellation and the input-volume adjustment flag; a December 2025 developer report on Chrome 142 traced a falling microphone level to automatic gain control. Chrome 141 shipped `echoCancellation` modes (`"all"`, `"remote-only"`). The `voiceIsolation` constraint only takes effect on some ChromeOS devices. | Needs device testing on macOS, Windows and Android |
| Firefox | Supports all three unprefixed since version 55. Mozilla's tests show `echoCancellation: false` also turns noise suppression and gain control off unless they are requested. | Needs device testing |
| Safari, desktop and iOS | No current source found. A 2017 table listed noise suppression and gain control as unsupported constraints in Safari 11. MDN marks `noiseSuppression` as limited availability. | Unverified; needs device testing |
| All | The W3C spec has all three defaulting to `true`. Setting `false` is a request, not a guarantee. | — |

The capture code should request all three as `false`, read back `getSettings()` and
`getCapabilities()` on the track, record what was actually applied, and pass it to the decoder. The
classifier should be trained on processed audio as well, in case a platform cannot turn processing
off.

## Consequences

- PRD 2.9 and 4.9 can cite sources for every traditional pattern they use, and 4.9 should broaden
  "traditional timeline" to include counted cycles such as tala.
- The codec (M1) can read [`specs/timelines/codebook.v0.json`](../specs/timelines/codebook.v0.json)
  directly. Its path is now a contract.
- The 16-pulse traditional claves sit at the minimum distance, so voting across cycles is a hard
  requirement of the decoder, not an option.
- Ewe and Yorùbá share one pattern under rotation, so misplacing the downbeat can swap them. The
  header check value catches this; the M3 tests should measure it.
- The meter-by-family rule is a draft heuristic with no linguistic basis beyond grouping; it should
  be revisited when the listening tests show what people actually tell apart.
- The browser-audio item stays open until the hardware test (M0 task 4) reads back the applied
  settings on real devices.

## Still unverified

- Shiko's origin; the Arará attribution; Kete, Adowa, Manding, partido alto and Makuta notation.
- Every generated pattern's acceptability to speakers of that language.
- Safari and iOS capture behaviour, and Chrome's behaviour on each operating system.

## Sources

- [Toussaint 2005, The Euclidean algorithm generates traditional musical rhythms](https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf)
- [Toussaint, The rhythm that conquered the world](https://cgm.cs.mcgill.ca/~godfried/publications/Percussive-Notes-Web.pdf)
- [Demaine et al. 2009, The distance geometry of music](https://arxiv.org/abs/0705.4085)
- [Agawu 2006, Structural analysis or cultural analysis?](https://music.arts.uci.edu/abauer/6.2/readings/Agawu_JAMS_06.pdf)
- [Leake, Perspectives on the standard African bell](https://web.uvic.ca/~aschloss/course_mat/MU320/Global%20Rhtyhm%20and%20Human%20Consciousness/ARTICLES%20AND%20REFS%20FOR%20320/perspectives_standard_african_bell.pdf)
- [CUNY Graduate Center, Ghanaian timelines (kpanlogo, gahu)](https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=2060&context=gc_pubs)
- [Meter, feel, and phrasing in West African bell patterns: Asante Kete](https://scholarworks.brandeis.edu/esploro/outputs/journalArticle/Meter-Feel-and-Phrasing-in-West/9924187380801921)
- [Smithsonian Folkways, Braiding rhythms](https://folkways.si.edu/braiding-rhythms-the-role-of-bell-patterns-in-west-african-and-afro-caribbean-music/tools-for-teaching/smithsonian)
- [Wikipedia, Bell pattern](https://en.wikipedia.org/wiki/Bell_pattern) · [Clave](https://en.wikipedia.org/wiki/Clave_(rhythm)) · [Kpanlogo](https://en.wikipedia.org/wiki/Kpanlogo) · [Agbekor](https://en.wikipedia.org/wiki/Agbekor) · [Teental](https://en.wikipedia.org/wiki/Teental) · [Rhythm in Turkish music](https://en.wikipedia.org/wiki/Rhythm_in_Turkish_music)
- [Maqam World, Arabic iqa'at](https://www.maqamworld.com/en/iqaa.php) · [Organology, Arabic rhythm patterns](https://rythm.organology.net/rhythms)
- [TDV İslâm Ansiklopedisi, Yürük aksak](https://islamansiklopedisi.org.tr/yuruk-aksak)
- [Moore, Soleá and bulerías](https://pages.ucsd.edu/~moore/solbul.pdf)
- [A musical analysis of Afro-Cuban batá drumming (CUNY)](https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=4024&context=gc_etds)
- [Chromium issue 327472528](https://issues.chromium.org/issues/327472528) · [Chrome voiceIsolation intent to ship](https://groups.google.com/a/chromium.org/g/blink-dev/c/hPMvCu-3iPA)
- [MDN, media constraints](https://developer.mozilla.org/en-US/docs/Web/API/Media_Streams_API/Constraints) · [MDN, getCapabilities()](https://developer.mozilla.org/en-US/docs/Web/API/MediaStreamTrack/getCapabilities) · [W3C mediacapture-extensions](https://w3c.github.io/mediacapture-extensions/)
- [Mozilla default audio constraints test](https://arai.searchfox.org/firefox-main/source/dom/media/webrtc/tests/mochitests/test_defaultAudioConstraints.html) · [addpipe, getUserMedia audio constraints](https://blog.addpipe.com/audio-constraints-getusermedia/)
