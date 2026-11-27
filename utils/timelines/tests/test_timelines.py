"""Tests for the timeline tooling.

Run: uv run --project utils/timelines pytest utils/timelines/tests
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from timelines.catalogue import CATALOGUE, SOURCES, secular
from timelines.cli import main, spec_document
from timelines.codebook import MIN_DISTANCE, REQUESTS, build
from timelines.patterns import (
    Pattern,
    candidates,
    cycle_distance,
    euclidean,
    hamming,
    rotation_invariant_distance,
)


def test_parse_round_trip() -> None:
    assert str(Pattern.parse("x..x..x.")) == "x..x..x."
    with pytest.raises(ValueError):
        Pattern.parse("x-x")


def test_euclidean_is_maximally_even() -> None:
    assert Pattern.parse("x..x..x.") in euclidean(3, 8).rotations()
    assert sorted(euclidean(3, 8).intervals()) == [2, 3, 3]
    assert sorted(euclidean(7, 12).intervals()) == [1, 1, 2, 2, 2, 2, 2]
    assert sorted(euclidean(5, 16).intervals()) == [3, 3, 3, 3, 4]


def test_standard_pattern_is_a_euclidean_rotation() -> None:
    standard = CATALOGUE["standard"].pattern
    assert standard in euclidean(7, 12).rotations()


def test_aksak_is_e_4_9() -> None:
    assert CATALOGUE["aksak"].pattern in euclidean(4, 9).rotations()


def test_toussaint_claves_differ_from_son_by_one_stroke() -> None:
    son = CATALOGUE["son"].pattern
    for key in ("rumba", "bossa", "soukous", "gahu", "shiko"):
        assert hamming(son, CATALOGUE[key].pattern) == 2


def test_distances() -> None:
    a = Pattern.parse("x.x.x.x.")
    doubled = Pattern.parse("x.x.x.x.x.x.x.x.")
    assert cycle_distance(a, doubled) == 0
    assert rotation_invariant_distance(Pattern.parse("x..x..x."), Pattern.parse("x..x.x..")) == 0
    assert cycle_distance(Pattern.parse("x..x..x..x.."), Pattern.parse("x...x...x...x...")) > 0


def test_candidates_have_downbeat() -> None:
    assert all(p.has_downbeat for p, _ in candidates(12, (5, 7)))


def test_religious_timelines_are_refused() -> None:
    with pytest.raises(ValueError):
        secular("bata")


def test_codebook_meets_rules() -> None:
    book = build()
    patterns = [e.pattern for e in book.entries]
    assert len(set(patterns)) == len(patterns) == len(REQUESTS)
    assert all(p.has_downbeat for p in patterns)
    assert book.min_same_meter() >= MIN_DISTANCE
    assert book.min_distance() >= MIN_DISTANCE
    for entry in book.entries:
        assert entry.pattern.pulses == entry.request.pulses
        if entry.request.timeline:
            assert CATALOGUE[entry.request.timeline].context != "religious"


def test_spec_sources_resolve() -> None:
    document = spec_document(build(), "2026-11-27")
    assert document["version"]
    for entry in document["entries"]:
        for key in entry["sources"]:
            assert key in SOURCES


def test_cli_dry_run_writes_nothing(tmp_path: Path) -> None:
    assert main(["--root", str(tmp_path), "--date", "2026-11-27"]) == 0
    assert not any(tmp_path.rglob("*"))


def test_cli_apply_never_overwrites_a_report(tmp_path: Path) -> None:
    (tmp_path / "decisions" / "evals").mkdir(parents=True)
    for _ in range(2):
        assert main(["--root", str(tmp_path), "--date", "2026-11-27", "--apply"]) == 0
    reports = sorted(p.name for p in (tmp_path / "decisions" / "evals").iterdir())
    assert reports == ["2026-11-27-timeline-codebook-2.md", "2026-11-27-timeline-codebook.md"]
    spec = json.loads((tmp_path / "specs" / "timelines" / "codebook.v0.json").read_text())
    assert spec["version"] and len(spec["entries"]) == len(REQUESTS)


def test_generated_entries_survive_a_lost_downbeat() -> None:
    book = build()
    for entry in book.entries:
        if entry.request.kind != "generated":
            continue
        for other in book.entries:
            if other is entry or other.pattern.pulses != entry.pattern.pulses:
                continue
            assert rotation_invariant_distance(entry.pattern, other.pattern) >= MIN_DISTANCE
