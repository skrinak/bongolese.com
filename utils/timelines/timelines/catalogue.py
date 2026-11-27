"""Documented traditional timelines and the sources behind them.

Every entry names its people, instrument and context, and whether that context is religious. The
codebook only draws on entries whose ``context`` is ``"secular"``. See the package docstring for how
to run.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from timelines.patterns import Pattern

Context = Literal["secular", "religious", "mixed", "not-a-timeline"]


@dataclass(frozen=True)
class Source:
    key: str
    citation: str
    url: str


@dataclass(frozen=True)
class Timeline:
    key: str
    name: str
    box: str
    tradition: str
    instrument: str
    context: Context
    note: str
    sources: tuple[str, ...]

    @property
    def pattern(self) -> Pattern:
        return Pattern.parse(self.box)


SOURCES: dict[str, Source] = {
    s.key: s
    for s in (
        Source(
            "toussaint2005",
            "Toussaint, G. (2005). The Euclidean algorithm generates traditional musical rhythms. "
            "Proceedings of BRIDGES: Mathematical Connections in Art, Music and Science.",
            "https://cgm.cs.mcgill.ca/~godfried/publications/banff.pdf",
        ),
        Source(
            "toussaint-clave",
            "Toussaint, G. The rhythm that conquered the world: what makes a 'good' rhythm good? "
            "Percussive Notes.",
            "https://cgm.cs.mcgill.ca/~godfried/publications/Percussive-Notes-Web.pdf",
        ),
        Source(
            "demaine2009",
            "Demaine, E. D. et al. (2009). The distance geometry of music. Computational Geometry "
            "42(5).",
            "https://arxiv.org/abs/0705.4085",
        ),
        Source(
            "agawu2006",
            "Agawu, K. (2006). Structural analysis or cultural analysis? Competing perspectives on "
            "the 'standard pattern' of West African rhythm. Journal of the American Musicological "
            "Society 59(1).",
            "https://music.arts.uci.edu/abauer/6.2/readings/Agawu_JAMS_06.pdf",
        ),
        Source(
            "leake",
            "Leake, J. Perspectives on the standard African bell (course reading, University of "
            "Victoria).",
            "https://web.uvic.ca/~aschloss/course_mat/MU320/Global%20Rhtyhm%20and%20Human%20"
            "Consciousness/ARTICLES%20AND%20REFS%20FOR%20320/perspectives_standard_african_bell.pdf",
        ),
        Source(
            "cuny-timelines",
            "City University of New York, Graduate Center publication on Ghanaian timelines "
            "(kpanlogo, gahu) citing Locke, Drum Gahu.",
            "https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=2060&context=gc_pubs",
        ),
        Source(
            "wiki-bell",
            "Wikipedia, Bell pattern.",
            "https://en.wikipedia.org/wiki/Bell_pattern",
        ),
        Source(
            "wiki-clave",
            "Wikipedia, Clave (rhythm).",
            "https://en.wikipedia.org/wiki/Clave_(rhythm)",
        ),
        Source(
            "wiki-kpanlogo",
            "Wikipedia, Kpanlogo.",
            "https://en.wikipedia.org/wiki/Kpanlogo",
        ),
        Source(
            "wiki-agbekor",
            "Wikipedia, Agbekor.",
            "https://en.wikipedia.org/wiki/Agbekor",
        ),
        Source(
            "folkways",
            "Smithsonian Folkways, Braiding rhythms: the role of bell patterns in West African and "
            "Afro-Caribbean music.",
            "https://folkways.si.edu/braiding-rhythms-the-role-of-bell-patterns-in-west-african-and-"
            "afro-caribbean-music/tools-for-teaching/smithsonian",
        ),
        Source(
            "maqamworld",
            "Maqam World, Arabic iqa'at.",
            "https://www.maqamworld.com/en/iqaa.php",
        ),
        Source(
            "organology-iqaat",
            "Organology rhythm trainer, Arabic rhythm patterns with dum-tak notation.",
            "https://rythm.organology.net/rhythms",
        ),
        Source(
            "turkish-usul",
            "Wikipedia, Rhythm in Turkish music (usul).",
            "https://en.wikipedia.org/wiki/Rhythm_in_Turkish_music",
        ),
        Source(
            "tdv-aksak",
            "TDV Islam Ansiklopedisi, Yürük aksak.",
            "https://islamansiklopedisi.org.tr/yuruk-aksak",
        ),
        Source(
            "flamenco-moore",
            "Moore, P. Soleá and bulerías compás (University of California San Diego).",
            "https://pages.ucsd.edu/~moore/solbul.pdf",
        ),
        Source(
            "tintal",
            "Wikipedia, Teental; National Institute of Open Schooling, Hindustani music practical "
            "book 2, chapter 4.",
            "https://en.wikipedia.org/wiki/Teental",
        ),
        Source(
            "bata-cuny",
            "A musical analysis of Afro-Cuban batá drumming (CUNY Graduate Center dissertation).",
            "https://academicworks.cuny.edu/cgi/viewcontent.cgi?article=4024&context=gc_etds",
        ),
        Source(
            "kete",
            "Meter, feel, and phrasing in West African bell patterns: the example of Asante Kete "
            "from Ghana (Brandeis University).",
            "https://scholarworks.brandeis.edu/esploro/outputs/journalArticle/"
            "Meter-Feel-and-Phrasing-in-West/9924187380801921",
        ),
    )
}


CATALOGUE: dict[str, Timeline] = {
    t.key: t
    for t in (
        Timeline(
            "standard",
            "Standard pattern (seven-stroke bell)",
            "x.x.xx.x.x.x",
            "Ewe (Agbekor, Agbadza), Yorùbá and much of West Africa; in Cuba the bembé bell and "
            "the bell of Congo-derived palo",
            "iron bell (gankogui, agogo, guataca)",
            "mixed",
            "Secular in Ewe Agbekor today, a former war dance now performed for cultural "
            "presentations and funerals. Religious in Cuban bembé (Lucumí) and palo (Congo).",
            ("agawu2006", "leake", "wiki-bell", "wiki-agbekor", "toussaint2005"),
        ),
        Timeline(
            "son",
            "Son clave (3-2)",
            "x..x..x...x.x...",
            "Cuban son; identical to the Ga kpanlogo bell (nono) in Ghana",
            "claves; nono bell",
            "secular",
            "One of Toussaint's six fundamental 16-pulse claves.",
            ("toussaint-clave", "wiki-clave", "wiki-kpanlogo", "cuny-timelines"),
        ),
        Timeline(
            "rumba",
            "Rumba clave (3-2)",
            "x..x...x..x.x...",
            "Cuban rumba (guaguancó, yambú, columbia)",
            "claves",
            "secular",
            "Differs from son clave in one stroke.",
            ("toussaint-clave", "wiki-clave"),
        ),
        Timeline(
            "bossa",
            "Bossa nova clave",
            "x..x..x...x..x..",
            "Brazilian bossa nova",
            "rim click, claves",
            "secular",
            "One of Toussaint's six fundamental 16-pulse claves.",
            ("toussaint-clave",),
        ),
        Timeline(
            "soukous",
            "Soukous clave",
            "x..x..x...xx....",
            "Congolese soukous, popular dance music sung mainly in Lingala",
            "claves, snare rim",
            "secular",
            "One of Toussaint's six fundamental 16-pulse claves.",
            ("toussaint-clave",),
        ),
        Timeline(
            "gahu",
            "Gahu bell",
            "x..x..x...x...x.",
            "Ewe gahu, a recreational social dance from Ghana and Benin",
            "gankogui double bell (first stroke on the low bell)",
            "secular",
            "One of Toussaint's six fundamental 16-pulse claves; see Locke, Drum Gahu.",
            ("toussaint-clave", "cuny-timelines"),
        ),
        Timeline(
            "shiko",
            "Shiko clave",
            "x...x.x...x.x...",
            "Listed by Toussaint as a West African clave; origin attribution not verified here",
            "bell or claves",
            "secular",
            "Not used in the codebook until its origin is confirmed.",
            ("toussaint-clave",),
        ),
        Timeline(
            "tresillo",
            "Tresillo",
            "x..x..x.",
            "Widespread in sub-Saharan Africa and the Afro-Atlantic diaspora; first half of son "
            "clave",
            "claves, bell, bass",
            "secular",
            "E(3,8). Too widespread to identify any one language.",
            ("toussaint2005", "wiki-clave"),
        ),
        Timeline(
            "maqsum",
            "Maqsum (iqa')",
            "xx.xx.x.",
            "Arabic music across the Levant, Egypt and the Gulf",
            "darbuka, riq (dum and tek merged into one onset line)",
            "secular",
            "D T . T D . T . in eighth notes. The clave carries onsets only, so the dum/tek "
            "distinction is lost.",
            ("maqamworld", "organology-iqaat"),
        ),
        Timeline(
            "aksak",
            "Aksak usul (2+2+2+3)",
            "x.x.x.x..",
            "Turkish folk and art music",
            "darbuka, def, davul",
            "secular",
            "E(4,9). Sources differ on the internal grouping; 2+2+2+3 is the common folk form.",
            ("turkish-usul", "tdv-aksak", "toussaint2005"),
        ),
        Timeline(
            "solea",
            "Soleá compás accents",
            "..x..x.x.x.x",
            "Andalusian flamenco (soleá; bulerías at a faster tempo)",
            "palmas, guitar",
            "secular",
            "Accents on counts 3, 6, 8, 10, 12. Starts off the downbeat, so it needs re-anchoring "
            "before use.",
            ("flamenco-moore",),
        ),
        Timeline(
            "tintal",
            "Tintal clap structure",
            "x...x.......x...",
            "Hindustani classical music",
            "hand cheironomy (tali on 1, 5, 13; khali wave on 9)",
            "not-a-timeline",
            "A tala is a counted cycle, not a played ostinato. Only the claps are used as onsets.",
            ("tintal",),
        ),
        Timeline(
            "bata",
            "Batá toques (not encoded)",
            "x...........",
            "Lucumí (Yorùbá-derived) worship in Cuba",
            "consecrated batá drums (añá, fundamento)",
            "religious",
            "Placeholder only. Consecrated batá rhythms are excluded from Bongolese entirely.",
            ("bata-cuny",),
        ),
    )
}


def secular(key: str) -> Timeline:
    timeline = CATALOGUE[key]
    if timeline.context == "religious":
        raise ValueError(f"{key} is a religious timeline and may not be assigned")
    return timeline
