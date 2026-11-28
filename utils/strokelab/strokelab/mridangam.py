"""Mridangam separability: the M0 S2 method run on the CompMusic Mridangam Stroke Dataset.

Research only. The dataset is CC BY-NC (Freesound pack 14159 by akshaylaya, Zenodo
record 1265188); its audio stays in scratch/ and is never exported or shipped.
Extract mridangam_stroke_1.0.zip into scratch/mridangam/data/ first, then run from
the repository root:

    uv run --project utils/strokelab python -m strokelab.mridangam

Options: --quick (fewer renders), --workers N, --seed S, --max-files N (cap on
recordings per class, default 60).

Framings, all with the S2 channel simulator, a preceding stroke 125 ms earlier
in 85% of examples, log-mel windows of 50 and 100 ms, logistic regression, and
two folds split by recording (file):
1. stroke: the strokes as classes, all tonics pooled; then each tonic alone,
   since a kit can use only one tuning.
2. stroke x tonic: every stroke at every tonic as its own class, to see whether
   a second drum tuned differently adds separable classes.
3. combined: the current 16-stroke VCSL kit plus the mridangam strokes at the
   best tonic, selected together.
Writes decisions/evals/<date>-mridangam-separability.md and
a mridangam-results.json in the strokelab scratch directory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import os
import re
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from strokelab import characterise
from strokelab.experiment import (
    CONDITIONS,
    MASK_DB,
    SELECT_CONDITION,
    WINDOWS,
    Candidate,
    _init,
    coexistence,
    evaluate_subset,
    make_model,
    max_pair,
    report_path,
    restricted_confusion,
    select_sets,
    split_window,
    stroke_data,
    usable_candidates,
)
from strokelab.fetch import REPO_ROOT
from strokelab.samples import SR, band_share, envelope, load_mono, tail_db

logger = logging.getLogger(__name__)

DATA = REPO_ROOT / "scratch" / "mridangam" / "data" / "mridangam_stroke_1.0"
OUT = REPO_ROOT / "scratch" / "strokelab"
RESULTS = OUT / "results.json"
NAME = re.compile(r"^\d+__akshaylaya__(?P<stroke>[a-z]+)-(?P<tonic>[a-z#]+)-(?P<index>\d+)\.wav$", re.IGNORECASE)
MIN_FILES = 10
MIN_SECONDS = 0.08
SILENT_DBFS = -45.0
KINDS = ("logreg",)


@dataclass(frozen=True)
class Recording:
    path: Path
    stroke: str
    tonic: str


def catalogue() -> tuple[list[Recording], list[tuple[str, str]]]:
    recordings: list[Recording] = []
    rejected: list[tuple[str, str]] = []
    for path in sorted(DATA.glob("*/*.wav")):
        match = NAME.match(path.name)
        if not match:
            rejected.append((path.name, "name does not match stroke-tonic-index"))
            continue
        tonic = path.parent.name
        raw, _ = sf.read(str(path), always_2d=True, dtype="float64")
        raw_peak = float(np.abs(raw).max()) if raw.size else 0.0
        if len(raw) < MIN_SECONDS * SR:
            rejected.append((path.name, f"shorter than {MIN_SECONDS * 1000:.0f} ms"))
            continue
        if raw_peak < 10 ** (SILENT_DBFS / 20):
            rejected.append((path.name, f"peak below {SILENT_DBFS:.0f} dBFS"))
            continue
        recordings.append(Recording(path=path, stroke=match["stroke"].lower(), tonic=tonic))
    return recordings, rejected


def stroke_stats(paths: list[Path]) -> dict[str, float]:
    rows = []
    for p in paths[:40]:
        x = load_mono(p)
        body = x[: int(0.3 * SR)]
        env = envelope(x, SR, 5.0)
        peak_index = int(np.argmax(env))
        truncated = len(x) - peak_index < int(0.125 * SR) + int(0.01 * SR)
        end_db = float(20 * np.log10(env[-int(0.005 * SR)] / (env[peak_index] + 1e-12) + 1e-12))
        rows.append(
            {
                "below300": band_share(body, SR, 300),
                "below500": band_share(body, SR, 500),
                "tail125_db": tail_db(x, SR) if not truncated else end_db,
                "truncated": float(truncated),
                "end_db": end_db,
                "length_ms": 1000 * len(x) / SR,
            }
        )
    return {k: float(np.median([r[k] for r in rows])) for k in rows[0]} | {"truncated_share": float(np.mean([r["truncated"] for r in rows]))}


def build_candidates(groups: dict[str, list[Path]], max_files: int) -> tuple[list[Candidate], dict[str, str], dict[str, dict]]:
    cands: list[Candidate] = []
    excluded: dict[str, str] = {}
    stats: dict[str, dict] = {}
    for name, paths in sorted(groups.items()):
        if len(paths) < MIN_FILES:
            excluded[name] = f"only {len(paths)} recordings (minimum {MIN_FILES})"
            continue
        chosen = sorted(paths)[: max_files]
        s = stroke_stats(chosen)
        stats[name] = s | {"files": len(paths)}
        folds = [[str(p) for p in chosen[0::2]], [str(p) for p in chosen[1::2]]]
        cands.append(
            Candidate(
                name=name,
                family="mridangam",
                folds=folds,
                below300=s["below300"],
                below400=s["below500"],
                below500=s["below500"],
                decay_ms=s["length_ms"],
                tail125_db=s["tail125_db"],
            )
        )
    return cands, excluded, stats


def train_and_test(pool, cands: list[Candidate], counts: dict[str, int], seed: int) -> tuple[dict, str, np.ndarray, np.ndarray, dict]:
    probas: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for fold in (0, 1):
        x, y = stroke_data(pool, cands, fold, "train", "train", counts["train"], seed + 1)
        tests = {cond: stroke_data(pool, cands, fold, "test", cond, counts["test"], seed + 2 + i) for i, cond in enumerate(CONDITIONS)}
        for kind in KINDS:
            for w in WINDOWS:
                model = make_model(kind).fit(split_window(x, w), y)
                for cond, (xt, yt) in tests.items():
                    probas[f"{kind}@{w:.0f}"][cond].append((model.predict_proba(split_window(xt, w)), yt))
    table: dict[str, dict[str, float]] = {}
    for key, conds in probas.items():
        table[key] = {}
        for cond, parts in conds.items():
            proba = np.concatenate([p for p, _ in parts])
            truth = np.concatenate([t for _, t in parts])
            table[key][cond] = float(np.mean(np.argmax(proba, axis=1) == truth))
    chosen = max(table, key=lambda k: table[k][SELECT_CONDITION])
    sel_proba = np.concatenate([p for p, _ in probas[chosen][SELECT_CONDITION]])
    sel_truth = np.concatenate([t for _, t in probas[chosen][SELECT_CONDITION]])
    per_condition_class = {}
    for cond, parts in probas[chosen].items():
        proba = np.concatenate([p for p, _ in parts])
        truth = np.concatenate([t for _, t in parts])
        pred = np.argmax(proba, axis=1)
        per_condition_class[cond] = {c.name: float(np.mean(pred[truth == i] == i)) for i, c in enumerate(cands)}
    return table, chosen, sel_proba, sel_truth, per_condition_class


def worst_pairs(proba: np.ndarray, truth: np.ndarray, cands: list[Candidate], subset: list[int], n: int = 6) -> list[tuple[str, str, float]]:
    conf = restricted_confusion(proba, truth, subset)
    off = conf.copy()
    np.fill_diagonal(off, 0)
    order = np.argsort(off.ravel())[::-1][:n]
    out = []
    for flat in order:
        i, j = np.unravel_index(flat, off.shape)
        if off[i, j] > 0:
            out.append((cands[subset[i]].name, cands[subset[j]].name, float(off[i, j])))
    return out


def run_framing(label: str, cands: list[Candidate], extra_pool: list[str], counts: dict[str, int], args, targets: tuple[int, ...], evaluate: tuple[int, ...]) -> dict:
    started = time.time()
    prev_pool = [spec for c in cands for spec in c.specs] + extra_pool
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init, initargs=(prev_pool, args.seed)) as pool:
        table, chosen, proba, truth, per_class = train_and_test(pool, cands, counts, args.seed)
        kind, window = chosen.split("@")[0], float(chosen.split("@")[1])
        selection = select_sets(proba, truth, len(cands), tuple(k for k in targets if k < len(cands)))
        all_idx = list(range(len(cands)))
        full_conf = restricted_confusion(proba, truth, all_idx)
        sets = {}
        for k, subset in selection["sets"].items():
            entry = {"members": [cands[i].name for i in subset]}
            if k in evaluate:
                entry["eval"] = evaluate_subset(pool, cands, subset, counts, args.seed + 5 + k, window, kind)
            sets[k] = entry
        largest = selection["largest_under_1pct"]
        result = {
            "label": label,
            "candidates": [c.name for c in cands],
            "model_table": table,
            "chosen": chosen,
            "full_accuracy": {cond: float(np.mean(list(v.values()))) for cond, v in per_class.items()},
            "full_max_pair": max_pair(full_conf),
            "per_class": per_class,
            "worst_pairs": worst_pairs(proba, truth, cands, all_idx),
            "largest": [cands[i].name for i in largest],
            "largest_indices": largest,
            "sets": sets,
            "minutes": (time.time() - started) / 60,
        }
        if args.coexist_for == label and largest:
            claves = [p for p in extra_pool if "/Claves/" in p]
            subset = selection["sets"].get(8, largest) if len(largest) < 8 else largest[:8]
            result["coexistence"] = coexistence(pool, cands, subset, claves, args.quick, args.seed + 9)
            result["coexistence_set"] = [cands[i].name for i in subset]
    logger.info("%s: %d candidates, largest under 1%% = %d (%s), %.1f min", label, len(cands), len(result["largest"]), ", ".join(result["largest"]), result["minutes"])
    return result


def vcsl_kit() -> tuple[list[Candidate], list[str]]:
    rows = characterise.measure_all()
    cands, claves, _, _ = usable_candidates(rows, characterise.duplicates(), characterise.defects(rows), kit=True)
    members = json.loads(RESULTS.read_text())["final_sets"]["16"]["members"]
    by_name = {c.name: c for c in cands}
    return [by_name[m] for m in members if m in by_name], claves


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}%"


def framing_section(r: dict, stats: dict[str, dict] | None = None) -> list[str]:
    lines = [f"### {r['label']}", ""]
    lines.append(f"Candidates ({len(r['candidates'])}): {', '.join(f'`{c}`' for c in r['candidates'])}.")
    lines.append("")
    lines.append(f"Model chosen at `{SELECT_CONDITION}`: `{r['chosen']}`. Run time {r['minutes']:.1f} min.")
    lines.append("")
    lines.append("| Condition | " + " | ".join(r["model_table"]) + " |")
    lines.append("|---|" + "---|" * len(r["model_table"]))
    for cond in CONDITIONS:
        lines.append(f"| {cond} | " + " | ".join(pct(r["model_table"][k][cond]) for k in r["model_table"]) + " |")
    lines.append("")
    lines.append(f"Full set worst pairwise confusion at `{SELECT_CONDITION}`: {pct(r['full_max_pair'])}. Worst pairs (true → heard):")
    lines.append("")
    for a, b, v in r["worst_pairs"]:
        lines.append(f"- `{a}` → `{b}`: {pct(v)}")
    lines.append("")
    lines.append(f"**Largest set with every pairwise confusion under 1% at `{SELECT_CONDITION}`: {len(r['largest'])} strokes** — {', '.join(f'`{m}`' for m in r['largest']) or 'none'}.")
    lines.append("")
    for k, s in sorted(r["sets"].items(), reverse=True):
        lines.append(f"Best {k}: {', '.join(f'`{m}`' for m in s['members'])}.")
        if "eval" in s:
            lines.append("")
            lines.append("| Condition | Held-out takes | Worst pair, held-out | Seen takes |")
            lines.append("|---|---|---|---|")
            for cond, e in s["eval"].items():
                lines.append(f"| {cond} | {pct(e['test_accuracy'])} | {pct(e['test_max_pair'])} | {pct(e['seen_accuracy'])} |")
        lines.append("")
    lines.append("Per-stroke accuracy, full set, held-out takes:")
    lines.append("")
    header = "| Stroke | air20 | air10 | air20-hp300 | air20-hp800 |"
    if stats:
        header = "| Stroke | Files | Below 300 Hz | Below 500 Hz | Level 125 ms after peak | Files cut before 125 ms | air20 | air10 | air20-hp300 | air20-hp800 |"
    lines.append(header)
    lines.append("|" + "---|" * (header.count("|") - 1))
    for name in r["candidates"]:
        cells = [pct(r["per_class"][c][name]) for c in ("air20", "air10", "air20-hp300", "air20-hp800")]
        if stats and name in stats:
            s = stats[name]
            masks = "masks" if s["tail125_db"] > MASK_DB else "clear"
            lines.append(
                f"| `{name}` | {s['files']} | {s['below300']:.2f} | {s['below500']:.2f} | {s['tail125_db']:.1f} dB ({masks}) | {pct(s['truncated_share'])} | " + " | ".join(cells) + " |"
            )
        else:
            lines.append(f"| `{name}` | " + " | ".join(cells) + " |")
    lines.append("")
    if "coexistence" in r:
        lines.append(f"Clave coexistence on {', '.join(f'`{m}`' for m in r['coexistence_set'])} (VCSL claves at 0 dB):")
        lines.append("")
        lines.append("| Mode | Condition | Clave hit rate | False alarms | Perfect cycles | Data accuracy on clave slots |")
        lines.append("|---|---|---|---|---|---|")
        for key, e in r["coexistence"].items():
            mode, db, cond = key.split("|")
            if db != "+0dB":
                continue
            lines.append(f"| {mode} | {cond} | {pct(e['hit_rate'])} | {pct(e['false_alarm_rate'])} | {pct(e['cycle_exact'])} | {pct(e['data_acc_with_clave'])} |")
        lines.append("")
    return lines


def write_report(path: Path, command: str, ctx: dict) -> None:
    lines = [
        "# Scorecard — mridangam stroke separability (simulated channel)",
        "",
        f"> **Generated artifact** — produced by `{command}` on {ctx['date']}. Written once, never",
        "> hand-edited; re-running writes a new dated file.",
        "",
        "> **Research only.** The audio is the CompMusic Mridangam Stroke Dataset (Zenodo record 1265188,",
        "> Freesound pack 14159 by akshaylaya), licensed **CC BY-NC**. It was used to measure separability and",
        "> was not copied out of `scratch/`; none of it can ship in the app.",
        "",
        f"Run time {ctx['minutes']:.1f} min · seed {ctx['seed']} · {'quick' if ctx['quick'] else 'full'} run · "
        f"{ctx['n_recordings']} usable recordings ({ctx['n_rejected']} rejected) · at most {ctx['max_files']} recordings per class · "
        f"renders per class per fold: {ctx['counts']['train']} train, {ctx['counts']['test']} test per condition.",
        "",
        "## Method",
        "",
        "- The S2 method from `decisions/evals/2026-11-27-stroke-separability.md`: preceding stroke 125 ms earlier in 85% of examples, the same simulated speaker, room, noise and codec channel, 40-band log-mel windows of 50 and 100 ms, logistic regression.",
        "- Two folds split by recording: every test sound comes from a recording the model never trained on.",
        "- Preceding strokes are drawn from the same framing's pool, so masking between mridangam strokes is part of the measurement.",
        f"- Classes with fewer than {MIN_FILES} recordings are excluded; recordings shorter than {MIN_SECONDS * 1000:.0f} ms are rejected.",
        "- \"Level 125 ms after peak\" is the median envelope level relative to the peak; above "
        f"{MASK_DB:.0f} dB the stroke masks the next one. Where the recording is cut before 125 ms, its level at the cut is used instead, so the value understates the real sustain.",
        "",
        "## Recordings",
        "",
        "| Stroke | " + " | ".join(ctx["tonics"]) + " | Total |",
        "|---|" + "---|" * (len(ctx["tonics"]) + 1),
    ]
    for stroke in ctx["strokes"]:
        counts = [ctx["file_counts"].get(f"{stroke}|{t}", 0) for t in ctx["tonics"]]
        lines.append(f"| `{stroke}` | " + " | ".join(str(c) for c in counts) + f" | {sum(counts)} |")
    lines.append("")
    if ctx["excluded"]:
        lines.append("Excluded classes: " + "; ".join(f"`{k}` ({v})" for k, v in ctx["excluded"].items()) + ".")
        lines.append("")
    if ctx["rejected_reasons"]:
        lines.append("Rejected recordings: " + "; ".join(f"{v} × {k}" for k, v in ctx["rejected_reasons"].items()) + ".")
        lines.append("")
    lines += ["## 1. Strokes as classes, tonics pooled", ""]
    lines += framing_section(ctx["pooled"], ctx["stats_pooled"])
    lines += ["## 1b. Strokes as classes, one tonic at a time", ""]
    lines.append("| Tonic | Largest under 1% | Members | Full-set accuracy air20 | Full-set worst pair |")
    lines.append("|---|---|---|---|---|")
    for tonic, r in ctx["per_tonic"].items():
        lines.append(f"| {tonic} | {len(r['largest'])} | {', '.join(f'`{m}`' for m in r['largest'])} | {pct(r['full_accuracy']['air20'])} | {pct(r['full_max_pair'])} |")
    lines.append("")
    lines.append(f"Best tonic: **{ctx['best_tonic']}**.")
    lines.append("")
    lines += framing_section(ctx["per_tonic"][ctx["best_tonic"]], ctx["stats_best_tonic"])
    lines += ["## 2. Stroke × tonic as classes", ""]
    lines += framing_section(ctx["stroke_tonic"])
    lines.append(f"Distinct strokes in the largest under-1% set: {ctx['stroke_tonic_distinct']} of {len(ctx['stroke_tonic']['largest'])} classes.")
    lines.append("")
    lines += ["## 3. Combined pool: current VCSL kit + mridangam (best tonic)", ""]
    lines += framing_section(ctx["combined"])
    for k, s in sorted(ctx["combined"]["sets"].items(), reverse=True):
        n = sum(1 for m in s["members"] if m.startswith("mridangam:"))
        lines.append(f"- Best {k}: {n} mridangam strokes.")
    n_largest = sum(1 for m in ctx["combined"]["largest"] if m.startswith("mridangam:"))
    lines.append(f"- Largest under-1% set: {len(ctx['combined']['largest'])} strokes, {n_largest} of them mridangam.")
    lines.append("")
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--seed", type=int, default=20261127)
    parser.add_argument("--max-files", type=int, default=60)
    args = parser.parse_args()
    args.coexist_for = "Best tonic"
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    started = time.time()
    counts = {"train": 40, "test": 20} if args.quick else {"train": 150, "test": 100}
    recordings, rejected = catalogue()
    tonics = sorted({r.tonic for r in recordings})
    strokes = sorted({r.stroke for r in recordings})
    logger.info("%d recordings, %d rejected, tonics %s, strokes %s", len(recordings), len(rejected), tonics, strokes)
    file_counts: dict[str, int] = defaultdict(int)
    for r in recordings:
        file_counts[f"{r.stroke}|{r.tonic}"] += 1
    vcsl, claves = vcsl_kit()

    pooled_groups: dict[str, list[Path]] = defaultdict(list)
    for r in recordings:
        pooled_groups[f"mridangam:{r.stroke}"].append(r.path)
    pooled_cands, excluded, stats_pooled = build_candidates(pooled_groups, args.max_files * len(tonics))
    pooled = run_framing("Pooled tonics", pooled_cands, claves, counts, args, (8,), (8,))

    per_tonic: dict[str, dict] = {}
    tonic_cands: dict[str, list[Candidate]] = {}
    tonic_stats: dict[str, dict] = {}
    for tonic in tonics:
        groups: dict[str, list[Path]] = defaultdict(list)
        for r in recordings:
            if r.tonic == tonic:
                groups[f"mridangam:{r.stroke}"].append(r.path)
        cands, _, stats = build_candidates(groups, args.max_files)
        tonic_cands[tonic], tonic_stats[tonic] = cands, stats
        quick_args = argparse.Namespace(**{**vars(args), "coexist_for": ""})
        per_tonic[tonic] = run_framing(f"Tonic {tonic}", cands, claves, counts, quick_args, (8,), ())
    best_tonic = max(per_tonic, key=lambda t: (len(per_tonic[t]["largest"]), per_tonic[t]["full_accuracy"]["air20"]))
    best = run_framing("Best tonic", tonic_cands[best_tonic], claves, counts, args, (8,), (8,))
    best["label"] = f"Best tonic ({best_tonic}), full evaluation"
    per_tonic[best_tonic] = best

    st_groups: dict[str, list[Path]] = defaultdict(list)
    for r in recordings:
        st_groups[f"mridangam:{r.stroke}@{r.tonic}"].append(r.path)
    st_cands, st_excluded, _ = build_candidates(st_groups, args.max_files)
    excluded |= {k: v for k, v in st_excluded.items() if not k.startswith("mridangam:bheem")}
    stroke_tonic = run_framing("Stroke × tonic", st_cands, claves, counts, args, (16, 8), ())
    distinct = len({m.split(":")[1].split("@")[0] for m in stroke_tonic["largest"]})

    combined_cands = vcsl + tonic_cands[best_tonic]
    combined = run_framing("Combined", combined_cands, claves, counts, args, (16, 8), (16,))

    rejected_reasons: dict[str, int] = defaultdict(int)
    for _, why in rejected:
        rejected_reasons[why] += 1
    today = dt.date.today().isoformat()
    ctx = {
        "date": today,
        "minutes": (time.time() - started) / 60,
        "seed": args.seed,
        "quick": args.quick,
        "max_files": args.max_files,
        "counts": counts,
        "n_recordings": len(recordings),
        "n_rejected": len(rejected),
        "rejected_reasons": dict(rejected_reasons),
        "tonics": tonics,
        "strokes": strokes,
        "file_counts": dict(file_counts),
        "excluded": excluded,
        "stats_pooled": stats_pooled,
        "stats_best_tonic": tonic_stats[best_tonic],
        "pooled": pooled,
        "per_tonic": per_tonic,
        "best_tonic": best_tonic,
        "stroke_tonic": stroke_tonic,
        "stroke_tonic_distinct": distinct,
        "combined": combined,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("mridangam-results-quick.json" if args.quick else "mridangam-results.json")).write_text(json.dumps(ctx, indent=1, default=str))
    command = "uv run --project utils/strokelab python -m strokelab.mridangam" + (" --quick" if args.quick else "")
    path = OUT / "mridangam-quick-report.md" if args.quick else report_path(today, "mridangam-separability")
    write_report(path, command, ctx)
    logger.info("report: %s", path)


if __name__ == "__main__":
    main()
