"""Rhythm patterns as onset sets on a cyclic pulse grid, and distances between them.

Patterns are written in box notation: ``x`` is an onset, ``.`` is a silent pulse, and the first
character is the downbeat that the Bongolese call marks. See the package docstring for how to run.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from math import lcm
from statistics import pvariance


@dataclass(frozen=True, order=True)
class Pattern:
    pulses: int
    onsets: frozenset[int]

    def __post_init__(self) -> None:
        if self.pulses < 1:
            raise ValueError("a pattern needs at least one pulse")
        if any(o < 0 or o >= self.pulses for o in self.onsets):
            raise ValueError(f"onsets {sorted(self.onsets)} fall outside {self.pulses} pulses")

    @classmethod
    def parse(cls, text: str) -> Pattern:
        cleaned = text.replace(" ", "").replace("|", "")
        if not cleaned or set(cleaned) - {"x", "."}:
            raise ValueError(f"pattern must use only 'x' and '.': {text!r}")
        return cls(len(cleaned), frozenset(i for i, c in enumerate(cleaned) if c == "x"))

    def __str__(self) -> str:
        return "".join("x" if i in self.onsets else "." for i in range(self.pulses))

    @property
    def sorted_onsets(self) -> list[int]:
        return sorted(self.onsets)

    @property
    def has_downbeat(self) -> bool:
        return 0 in self.onsets

    def rotate(self, steps: int) -> Pattern:
        return Pattern(self.pulses, frozenset((o - steps) % self.pulses for o in self.onsets))

    def rotations(self) -> list[Pattern]:
        seen: list[Pattern] = []
        for step in range(self.pulses):
            candidate = self.rotate(step)
            if candidate not in seen:
                seen.append(candidate)
        return seen

    def onset_rotations(self) -> list[Pattern]:
        return [p for p in self.rotations() if p.has_downbeat]

    def displacements(self) -> list[Pattern]:
        found: list[Pattern] = []
        for onset in self.sorted_onsets:
            for delta in (-1, 1):
                target = (onset + delta) % self.pulses
                if target in self.onsets:
                    continue
                moved = Pattern(self.pulses, (self.onsets - {onset}) | {target})
                if moved not in found:
                    found.append(moved)
        return found

    def tile(self, length: int) -> frozenset[int]:
        if length % self.pulses:
            raise ValueError(f"{length} is not a multiple of {self.pulses}")
        return frozenset(
            onset + cycle * self.pulses
            for cycle in range(length // self.pulses)
            for onset in self.onsets
        )

    def intervals(self) -> list[int]:
        ordered = self.sorted_onsets
        if not ordered:
            return []
        return [
            (ordered[(i + 1) % len(ordered)] - ordered[i]) % self.pulses or self.pulses
            for i in range(len(ordered))
        ]

    def unevenness(self) -> float:
        gaps = self.intervals()
        return pvariance(gaps) if len(gaps) > 1 else 0.0


def euclidean(onsets: int, pulses: int) -> Pattern:
    if not 0 < onsets <= pulses:
        raise ValueError(f"need 0 < onsets <= pulses, got E({onsets},{pulses})")
    return Pattern(pulses, frozenset((i * pulses) // onsets for i in range(onsets)))


def hamming(a: Pattern, b: Pattern) -> int:
    if a.pulses != b.pulses:
        raise ValueError("hamming distance needs patterns of equal length")
    return len(a.onsets ^ b.onsets)


def rotation_invariant_distance(a: Pattern, b: Pattern) -> int:
    return min(hamming(a, rotated) for rotated in b.rotations())


def cycle_distance(a: Pattern, b: Pattern) -> float:
    if a.pulses == b.pulses:
        return float(hamming(a, b))
    span = lcm(a.pulses, b.pulses)
    differing = len(a.tile(span) ^ b.tile(span))
    return differing * max(a.pulses, b.pulses) / span


def candidates(pulses: int, onset_counts: Iterable[int]) -> list[tuple[Pattern, str]]:
    found: dict[Pattern, str] = {}
    for count in onset_counts:
        base = euclidean(count, pulses)
        for rotated in base.rotations():
            if rotated.has_downbeat:
                found.setdefault(rotated, f"E({count},{pulses})")
        for rotated in base.rotations():
            for moved in rotated.displacements():
                if moved.has_downbeat:
                    found.setdefault(moved, f"near-E({count},{pulses})")
    return sorted(found.items(), key=lambda item: (len(item[0].onsets), str(item[0])))
