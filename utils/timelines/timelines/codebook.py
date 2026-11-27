"""Build the draft language codebook: one meter and one timeline pattern per language.

Assignment order is fixed: traditional patterns first, then the reserved neutral pattern, then
derived patterns (rotations or one-stroke displacements of a shared traditional pattern), then
generated Euclidean and near-Euclidean patterns chosen greedily to maximise the distance to every
entry already placed. A generated pattern must also differ from every same-meter entry by at least
the minimum distance under every rotation, so it stays distinct if the downbeat is lost. See the
package docstring for how to run.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Literal

from timelines.catalogue import secular
from timelines.patterns import Pattern, candidates, cycle_distance, rotation_invariant_distance

Kind = Literal["traditional", "reserved", "derived", "generated"]

CODEBOOK_VERSION = "0.1.0"
MIN_DISTANCE = 2

ONSET_COUNTS: dict[int, tuple[int, ...]] = {
    8: (3, 4, 5),
    9: (4, 5),
    12: (5, 6, 7),
    16: (5, 6, 7),
}


@dataclass(frozen=True)
class Request:
    code: str
    name: str
    family: str
    pulses: int
    kind: Kind
    timeline: str | None = None
    derive: Literal["rotation", "displacement"] | None = None
    note: str = ""


@dataclass(frozen=True)
class Entry:
    request: Request
    pattern: Pattern
    origin: str
    nearest: str = ""
    nearest_distance: float = 0.0


@dataclass
class Codebook:
    entries: list[Entry] = field(default_factory=list)

    def distance_to_placed(self, pattern: Pattern) -> list[float]:
        return [cycle_distance(pattern, e.pattern) for e in self.entries]

    def min_distance(self) -> float:
        return min(
            cycle_distance(a.pattern, b.pattern) for a, b in combinations(self.entries, 2)
        )

    def min_same_meter(self, rotation_invariant: bool = False) -> int:
        values = [
            rotation_invariant_distance(a.pattern, b.pattern)
            if rotation_invariant
            else int(cycle_distance(a.pattern, b.pattern))
            for a, b in combinations(self.entries, 2)
            if a.pattern.pulses == b.pattern.pulses
        ]
        return min(values)


REQUESTS: tuple[Request, ...] = (
    Request("ewe", "Ewe", "Niger-Congo / Kwa (Gbe)", 12, "traditional", "standard",
            note="Agbekor bell; the canonical orientation of the standard pattern."),
    Request("spa", "Spanish", "Indo-European / Romance", 16, "traditional", "son",
            note="Cuban son clave. Flamenco soleá is the alternative from Spain."),
    Request("por", "Portuguese", "Indo-European / Romance", 16, "traditional", "bossa",
            note="Brazilian bossa nova clave."),
    Request("lin", "Lingala", "Niger-Congo / Bantu", 16, "traditional", "soukous",
            note="Soukous clave. Overrides the Bantu 12-pulse group because the tradition is "
                 "documented in 16."),
    Request("arb", "Arabic", "Afroasiatic / Semitic", 8, "traditional", "maqsum",
            note="Maqsum onsets, dum and tek merged."),
    Request("tur", "Turkish", "Turkic", 9, "traditional", "aksak",
            note="Aksak usul, 2+2+2+3."),
    Request("und", "Direct IPA (no language)", "reserved", 8, "reserved",
            note="Neutral, evenly spaced pattern for input with no language."),
    Request("yor", "Yorùbá", "Niger-Congo / Volta-Niger", 12, "derived", "standard", "rotation",
            note="The standard pattern is shared with Ewe; Yorùbá takes another rotation. Batá "
                 "rhythms are excluded."),
    Request("fon", "Fon", "Niger-Congo / Kwa (Gbe)", 12, "derived", "standard", "displacement",
            note="Standard pattern with one stroke displaced. Cuban Arará rhythms are religious "
                 "and excluded."),
    Request("hin", "Hindi", "Indo-European / Indo-Aryan", 16, "derived", "tintal",
            note="Tintal clap positions. A tala is a counted cycle, not a played timeline."),
    Request("eng", "English", "Indo-European / Germanic", 16, "generated"),
    Request("fra", "French", "Indo-European / Romance", 16, "generated"),
    Request("rus", "Russian", "Indo-European / Slavic", 16, "generated"),
    Request("twi", "Twi", "Niger-Congo / Kwa (Akan)", 12, "generated",
            note="Kete and Adowa bells are documented in 12 but no pattern was sourced."),
    Request("swh", "Swahili", "Niger-Congo / Bantu", 12, "generated"),
    Request("kon", "Kikongo", "Niger-Congo / Bantu", 12, "generated",
            note="Cuban palo uses the standard pattern but is religious and excluded."),
    Request("zul", "Zulu", "Niger-Congo / Bantu", 12, "generated"),
    Request("amh", "Amharic", "Afroasiatic / Semitic", 8, "generated"),
    Request("hau", "Hausa", "Afroasiatic / Chadic", 8, "generated"),
    Request("cmn", "Mandarin", "Sino-Tibetan", 9, "generated"),
    Request("jpn", "Japanese", "Japonic", 9, "generated"),
)

NEUTRAL = Pattern.parse("x.x.x.x.")


def _score(pattern: Pattern, placed: Codebook) -> tuple[float, float]:
    distances = placed.distance_to_placed(pattern)
    if not distances:
        return (float("inf"), 0.0)
    return (min(distances), sum(distances))


def _rotation_safe(pattern: Pattern, placed: Codebook) -> bool:
    return all(
        rotation_invariant_distance(pattern, e.pattern) >= MIN_DISTANCE
        for e in placed.entries
        if e.pattern.pulses == pattern.pulses
    )


def _choose(
    options: list[tuple[Pattern, str]], placed: Codebook, rotation_safe: bool = False
) -> tuple[Pattern, str]:
    taken = {e.pattern for e in placed.entries}
    usable = [
        (p, origin)
        for p, origin in options
        if p not in taken and (not rotation_safe or _rotation_safe(p, placed))
    ]
    if not usable:
        raise ValueError("no unused candidate pattern is left")

    def key(item: tuple[Pattern, str]) -> tuple[float, int, float, float, str]:
        pattern, origin = item
        nearest, total = _score(pattern, placed)
        return (-nearest, 0 if origin.startswith("E(") else 1, pattern.unevenness(), -total,
                str(pattern))

    return min(usable, key=key)


def _options(request: Request) -> list[tuple[Pattern, str]]:
    if request.kind == "reserved":
        return [(NEUTRAL, "reserved")]
    if request.kind == "traditional":
        assert request.timeline is not None
        return [(secular(request.timeline).pattern, request.timeline)]
    if request.kind == "derived":
        assert request.timeline is not None
        base = secular(request.timeline).pattern
        if request.derive == "rotation":
            return [(p, f"{request.timeline} rotation") for p in base.onset_rotations()
                    if p != base]
        if request.derive == "displacement":
            return [(p, f"{request.timeline} displaced") for p in base.displacements()
                    if p.has_downbeat]
        return [(base, request.timeline)]
    return candidates(request.pulses, ONSET_COUNTS[request.pulses])


def build(requests: tuple[Request, ...] = REQUESTS) -> Codebook:
    book = Codebook()
    for request in requests:
        pattern, origin = _choose(_options(request), book, request.kind == "generated")
        if pattern.pulses != request.pulses:
            raise ValueError(f"{request.code}: pattern has {pattern.pulses} pulses, "
                             f"expected {request.pulses}")
        book.entries.append(Entry(request, pattern, origin))
    finished: list[Entry] = []
    for entry in book.entries:
        others = [e for e in book.entries if e is not entry]
        nearest = min(others, key=lambda e: cycle_distance(entry.pattern, e.pattern))
        finished.append(Entry(entry.request, entry.pattern, entry.origin, nearest.request.code,
                              cycle_distance(entry.pattern, nearest.pattern)))
    book.entries = finished
    if book.min_same_meter() < MIN_DISTANCE:
        raise ValueError(f"codebook minimum distance {book.min_same_meter()} is below "
                         f"{MIN_DISTANCE}")
    return book
