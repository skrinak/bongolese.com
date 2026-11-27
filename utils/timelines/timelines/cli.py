"""Write the draft codebook spec and its generated evaluation report.

Run from the repository root:

    uv run --project utils/timelines timelines-codebook            # dry run: report only
    uv run --project utils/timelines timelines-codebook --apply    # write both files

``--apply`` rewrites the spec at ``specs/timelines/codebook.v0.json`` and writes a new dated report
under ``decisions/evals/``. An existing report is never overwritten: a same-day re-run gets a
``-2``, ``-3`` suffix.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
from itertools import combinations
from pathlib import Path
from typing import Any

from timelines.catalogue import CATALOGUE, SOURCES
from timelines.codebook import CODEBOOK_VERSION, MIN_DISTANCE, Codebook, build
from timelines.patterns import cycle_distance, rotation_invariant_distance

logger = logging.getLogger(__name__)

COMMAND = "uv run --project utils/timelines timelines-codebook --apply"
SPEC_PATH = Path("specs") / "timelines" / "codebook.v0.json"
EVAL_DIR = Path("decisions") / "evals"


def spec_document(book: Codebook, generated_on: str) -> dict[str, Any]:
    used_sources: set[str] = set()
    entries = []
    for entry in book.entries:
        request = entry.request
        source_keys: list[str] = []
        if request.timeline:
            source_keys = list(CATALOGUE[request.timeline].sources)
            used_sources.update(source_keys)
        entries.append({
            "language": request.code,
            "name": request.name,
            "family": request.family,
            "pulses": entry.pattern.pulses,
            "pattern": str(entry.pattern),
            "onsets": entry.pattern.sorted_onsets,
            "kind": request.kind,
            "origin": entry.origin,
            "sources": source_keys,
            "note": request.note,
        })
    return {
        "version": CODEBOOK_VERSION,
        "status": "draft",
        "generated_by": COMMAND,
        "generated_on": generated_on,
        "rules": {
            "downbeat": "every pattern has an onset on pulse 0, which the call marks",
            "min_distance": MIN_DISTANCE,
            "distance": "Hamming distance between onset sets, rotation-sensitive; across meters, "
                        "both patterns tiled to their common cycle and scaled to the longer one",
            "excluded_contexts": ["religious"],
        },
        "entries": entries,
        "sources": {
            key: {"citation": SOURCES[key].citation, "url": SOURCES[key].url}
            for key in sorted(used_sources)
        },
    }


def _fmt(value: float) -> str:
    return f"{value:g}"


def report_markdown(book: Codebook, generated_on: str) -> str:
    lines = [
        "# Scorecard — draft timeline codebook",
        "",
        f"> **Generated artifact** — produced by `{COMMAND}` on {generated_on}. Written once, "
        "never hand-edited; re-running writes a new dated file.",
        "",
        f"Codebook version {CODEBOOK_VERSION}, {len(book.entries)} entries. Spec: "
        f"[`{SPEC_PATH.as_posix()}`](../../{SPEC_PATH.as_posix()}).",
        "",
        "## Codebook",
        "",
        "| Code | Language | Family | Pulses | Pattern | Onsets | Kind | Origin | Nearest | "
        "Distance |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in sorted(book.entries, key=lambda x: (x.pattern.pulses, x.request.code)):
        lines.append(
            f"| `{e.request.code}` | {e.request.name} | {e.request.family} | {e.pattern.pulses} | "
            f"`{e.pattern}` | {len(e.pattern.onsets)} | {e.request.kind} | {e.origin} | "
            f"`{e.nearest}` | {_fmt(e.nearest_distance)} |"
        )
    same = [
        (a, b) for a, b in combinations(book.entries, 2) if a.pattern.pulses == b.pattern.pulses
    ]
    cross = [
        (a, b) for a, b in combinations(book.entries, 2) if a.pattern.pulses != b.pattern.pulses
    ]
    tight = sorted(
        (int(cycle_distance(a.pattern, b.pattern)), a.request.code, b.request.code)
        for a, b in same
    )
    at_min = [f"`{x}`–`{y}`" for d, x, y in tight if d == tight[0][0]]
    rot_min = min(rotation_invariant_distance(a.pattern, b.pattern) for a, b in same)
    rot_zero = [
        f"`{a.request.code}`–`{b.request.code}`"
        for a, b in same
        if rotation_invariant_distance(a.pattern, b.pattern) == 0
    ]
    cross_min = min(cycle_distance(a.pattern, b.pattern) for a, b in cross)
    lines += [
        "",
        "## Distance summary",
        "",
        "| Measure | Value |",
        "|---|---|",
        f"| Minimum same-meter distance (rotation-sensitive) | {tight[0][0]} |",
        f"| Pairs at that minimum | {', '.join(at_min)} |",
        f"| Minimum cross-meter distance (tiled, per longer cycle) | {_fmt(cross_min)} |",
        f"| Minimum same-meter distance if the downbeat is lost (rotation-invariant) | {rot_min} |",
        f"| Pairs that are rotations of each other | {', '.join(rot_zero) or 'none'} |",
        "",
    ]
    for pulses in sorted({e.pattern.pulses for e in book.entries}):
        group = sorted(
            (e for e in book.entries if e.pattern.pulses == pulses), key=lambda x: x.request.code
        )
        codes = [e.request.code for e in group]
        lines += [
            f"### {pulses}-pulse group, rotation-sensitive Hamming distance",
            "",
            "| | " + " | ".join(f"`{c}`" for c in codes) + " |",
            "|---" * (len(codes) + 1) + "|",
        ]
        for a in group:
            cells = [
                "—" if a is b else str(int(cycle_distance(a.pattern, b.pattern))) for b in group
            ]
            lines.append(f"| `{a.request.code}` | " + " | ".join(cells) + " |")
        lines.append("")
    lines += [
        "## Traditional patterns catalogued",
        "",
        "| Key | Name | Pattern | Pulses | Context | Used |",
        "|---|---|---|---|---|---|",
    ]
    used = {e.request.timeline for e in book.entries if e.request.timeline}
    for t in CATALOGUE.values():
        if t.context == "religious":
            continue
        lines.append(
            f"| `{t.key}` | {t.name} | `{t.box}` | {t.pattern.pulses} | {t.context} | "
            f"{'yes' if t.key in used else 'no'} |"
        )
    lines.append("")
    return "\n".join(lines)


def next_report_path(root: Path, date: str) -> Path:
    stem = f"{date}-timeline-codebook"
    candidate = root / EVAL_DIR / f"{stem}.md"
    suffix = 2
    while candidate.exists():
        candidate = root / EVAL_DIR / f"{stem}-{suffix}.md"
        suffix += 1
    return candidate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--apply", action="store_true", help="write the spec and the report")
    parser.add_argument("--date", default=dt.date.today().isoformat())
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[3])
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    book = build()
    spec = json.dumps(spec_document(book, args.date), indent=2, ensure_ascii=False) + "\n"
    report = report_markdown(book, args.date)
    spec_path = args.root / SPEC_PATH
    report_path = next_report_path(args.root, args.date)

    for e in sorted(book.entries, key=lambda x: (x.pattern.pulses, x.request.code)):
        logger.info("%-4s %2d  %-16s %-11s nearest %s at %s", e.request.code, e.pattern.pulses,
                    e.pattern, e.request.kind, e.nearest, _fmt(e.nearest_distance))
    logger.info("minimum same-meter distance: %d", book.min_same_meter())

    if not args.apply:
        logger.info("dry run: would write %s and %s", spec_path, report_path)
        return 0
    spec_path.parent.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(spec, encoding="utf-8")
    report_path.write_text(report, encoding="utf-8")
    logger.info("wrote %s", spec_path)
    logger.info("wrote %s", report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
