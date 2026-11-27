"""M0 stroke separability experiment: pick the data stroke alphabet by simulation.

Run from the repository root after strokelab.fetch:

    uv run --project utils/strokelab python -m strokelab.experiment

Options: --quick (fewer renders, for a smoke test), --workers N, --seed S,
--families bongo,conga,... (restrict candidates to those instrument families),
--kit (add the VCSL drum-kit sounds, choke the ones whose tails mask the next
stroke, run a kit-led selection and a low-frequency check, and write
decisions/evals/<date>-stroke-separability-kit.md).

Steps:
1. Characterise every sample (strokelab.characterise) and build the candidate
   stroke classes: every non-clave class with at least two usable takes.
2. Split each class's takes into two folds (near-identical takes stay
   together), so every test sound comes from a take the model never trained on.
3. Render each example as the real operating condition: the previous stroke
   125 ms (+/- 15 ms) earlier, then the target, through strokelab.channel, with
   +/- 2 ms onset-estimate jitter on the analysis window.
4. Train logistic regression and an MLP on 50 ms and 100 ms log-mel windows;
   evaluate per channel condition. Also run a nearest-template baseline that is
   calibrated per session from one rendering of each stroke, like the preamble.
5. Select the largest stroke sets whose pairwise confusions are all under 1%
   at 20 dB SNR, plus the best 16, 12 and 8 sets; retrain on each and re-test.
6. Simulate 16-pulse phrases with a son clave timeline, with data strokes on
   reserved slots or overlaid, and measure clave detection.
7. Write decisions/evals/<date>-stroke-separability.md and
   results.json in the scratch/strokelab directory (read by strokelab.hwkit).
"""

from __future__ import annotations

import argparse
import datetime as dt
import itertools
import json
import logging
import os
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from strokelab import characterise
from strokelab.channel import CODECS, DIGITAL, Channel, NoiseBank, apply_codec, sample_channel, transmit
from strokelab.features import logmel
from strokelab.fetch import REPO_ROOT
from strokelab.samples import CHOKE_MS, KIT_FAMILIES, SR, band_share, choke_spec, classes, is_gesture, load_take, tail_db

logger = logging.getLogger(__name__)

OUT = REPO_ROOT / "scratch" / "strokelab"
EVALS = REPO_ROOT / "decisions" / "evals"
WINDOWS = (50.0, 100.0)
SPACING_S = 0.125
SELECT_CONDITION = "air20"
SON_CLAVE = (0, 3, 6, 10, 12)
SUSTAIN_MS = 1500.0
MASK_DB = -12.0

CONDITIONS: dict[str, dict] = {
    "digital": {"digital": True},
    "air30": {"snr": 30.0},
    "air20": {"snr": 20.0},
    "air10": {"snr": 10.0},
    "air20-codec": {"snr": 20.0, "codec": "forced"},
    "air20-hp300": {"snr": 20.0, "hp": (300.0,), "codec": None},
    "air20-hp800": {"snr": 20.0, "hp": (800.0,), "codec": None},
}

_STATE: dict = {}


def channel_for(condition: str, rng: np.random.Generator) -> Channel:
    if condition == "train":
        if rng.random() < 0.1:
            return DIGITAL
        return sample_channel(rng, [None, 30.0, 20.0, 15.0, 10.0][int(rng.integers(0, 5))])
    spec = CONDITIONS[condition]
    if spec.get("digital"):
        return DIGITAL
    codec = spec.get("codec", "random")
    if codec == "forced":
        codec = str(rng.choice(list(CODECS)))
    return sample_channel(rng, spec["snr"], hp_choices=spec.get("hp", (300.0, 500.0, 800.0)), codec=codec)


def _init(prev_pool: list[str], seed: int) -> None:
    _STATE["prev_pool"] = list(prev_pool)
    _STATE["noise"] = NoiseBank(np.random.default_rng(seed))


def _place(buffer: np.ndarray, clip: np.ndarray, at: int, gain: float) -> None:
    end = min(len(buffer), at + len(clip))
    buffer[at:end] += gain * clip[: end - at]


def _finish(renders: list[tuple[np.ndarray, Channel, list[int]]], rng: np.random.Generator) -> list[tuple[np.ndarray, list[int]]]:
    noise = _STATE["noise"]
    sent = [(transmit(x, ch, rng, noise), ch, onsets) for x, ch, onsets in renders]
    by_codec: dict[str | None, list[int]] = defaultdict(list)
    for i, (_, ch, _) in enumerate(sent):
        by_codec[ch.codec].append(i)
    out: list[np.ndarray | None] = [s for s, _, _ in sent]
    for codec, idx in by_codec.items():
        if codec is None:
            continue
        for i, y in zip(idx, apply_codec([sent[i][0] for i in idx], codec), strict=True):
            out[i] = y
    return [(out[i], sent[i][2]) for i in range(len(sent))]


def _jittered(onset: int, rng: np.random.Generator) -> int:
    return onset + int(np.clip(rng.normal(0, 0.002), -0.005, 0.005) * SR)


def render_strokes(job: tuple) -> np.ndarray:
    paths, condition, count, seed, session = job
    rng = np.random.default_rng(seed)
    pool = _STATE["prev_pool"]
    renders = []
    for k in range(count):
        target = load_take(paths[k % len(paths)])
        buffer = np.zeros(int(0.36 * SR))
        first = int(0.03 * SR)
        onset = first
        if rng.random() < 0.85:
            prev = load_take(pool[int(rng.integers(0, len(pool)))])
            _place(buffer, prev, first, 10 ** (rng.uniform(-9, 0) / 20))
            onset = first + int((SPACING_S + rng.uniform(-0.015, 0.015)) * SR)
        _place(buffer, target, onset, 10 ** (rng.uniform(-9, 0) / 20))
        renders.append((buffer, session or channel_for(condition, rng), [onset]))
    feats = []
    for y, onsets in _finish(renders, rng):
        at = _jittered(onsets[0], rng)
        feats.append(np.concatenate([logmel(y, at, w) for w in WINDOWS]))
    return np.stack(feats)


def render_phrases(job: tuple) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    data_paths, clave_paths, mode, clave_db, condition, count, seed = job
    rng = np.random.default_rng(seed)
    step = int(SPACING_S * SR)
    renders, labels, flags = [], [], []
    for _ in range(count):
        cycles = 2
        buffer = np.zeros(step * 16 * cycles + int(0.3 * SR))
        onsets, lab, flag = [], [], []
        for slot in range(16 * cycles):
            at = int(0.05 * SR) + slot * step
            has_clave = (slot % 16) in SON_CLAVE
            cls = -1
            if not (mode == "reserved" and has_clave):
                cls = int(rng.integers(0, len(data_paths)))
                takes = data_paths[cls]
                _place(buffer, load_take(takes[int(rng.integers(0, len(takes)))]), at, 10 ** (rng.uniform(-9, 0) / 20))
            if has_clave:
                clip = load_take(clave_paths[int(rng.integers(0, len(clave_paths)))])
                _place(buffer, clip, at, 10 ** ((clave_db + rng.uniform(-2, 0)) / 20))
            onsets.append(at)
            lab.append(cls)
            flag.append(has_clave)
        renders.append((buffer, channel_for(condition, rng), onsets))
        labels.append(lab)
        flags.append(flag)
    feats = []
    for y, onsets in _finish(renders, rng):
        feats.append(np.stack([logmel(y, _jittered(o, rng), 50.0) for o in onsets]))
    return np.concatenate(feats), np.concatenate(labels), np.concatenate(flags)


@dataclass
class Candidate:
    name: str
    family: str
    folds: list[list[str]]
    below300: float
    below400: float
    below500: float
    decay_ms: float
    tail125_db: float
    choked: bool = False

    @property
    def is_kit(self) -> bool:
        return self.family in KIT_FAMILIES

    @property
    def specs(self) -> list[str]:
        return self.folds[0] + self.folds[1]


def _choked_stats(spec: str) -> dict[str, float]:
    x = load_take(spec)
    body = x[: int(0.3 * SR)]
    return {
        "below300": band_share(body, SR, 300),
        "below400": band_share(body, SR, 400),
        "below500": band_share(body, SR, 500),
        "tail125_db": tail_db(np.pad(x, (0, SR)), SR),
    }


def usable_candidates(
    rows: list[dict], dupes: list[tuple[str, str, float]], defects: list[tuple[str, str]], kit: bool = False
) -> tuple[list[Candidate], list[str], dict[str, str], list[dict]]:
    silent = {f for f, why in defects if "near-silent" in why}
    partner: dict[str, str] = {}
    for a, b, _ in dupes:
        partner[b] = a
    by_file = {r["file"]: r for r in rows}
    result, claves, excluded, kit_report = [], [], {}, []
    for name, cls in sorted(classes().items()):
        if cls.family in KIT_FAMILIES and not kit:
            continue
        files = [s.rel for s in sorted(cls.samples, key=lambda s: s.take) if s.rel not in silent]
        if cls.is_timeline:
            claves += [str(REPO_ROOT / "scratch" / "vcsl" / f) for f in files]
            continue
        groups: dict[str, list[str]] = defaultdict(list)
        for f in files:
            groups[partner.get(f, f)].append(f)
        ordered = list(groups.values())
        stats = {k: float(np.median([by_file[f][k] for f in files])) if files else 0.0 for k in ("below300", "below400", "below500", "decay40_ms", "tail125_db")}
        report = {"name": name, "takes": len(files), **stats}
        if cls.family in KIT_FAMILIES and is_gesture(name):
            excluded[name] = "playing gesture (roll, crescendo, bow, scrape, rub or tap run), not a single stroke"
            kit_report.append(report | {"decision": "excluded: gesture"})
            continue
        if len(ordered) < 2:
            excluded[name] = "fewer than two usable takes"
            if cls.family in KIT_FAMILIES:
                kit_report.append(report | {"decision": "excluded: one take"})
            continue
        masks = stats["decay40_ms"] > SUSTAIN_MS or stats["tail125_db"] > MASK_DB
        if masks and cls.family not in KIT_FAMILIES:
            excluded[name] = f"sustained gesture, decays in {stats['decay40_ms'] / 1000:.1f} s and would mask the following strokes"
            continue
        folds: list[list[str]] = [[], []]
        for i, g in enumerate(ordered):
            folds[i % 2] += [str(REPO_ROOT / "scratch" / "vcsl" / f) for f in g]
        if masks:
            folds = [[choke_spec(p) for p in fold] for fold in folds]
            choked = _choked_stats(folds[0][0])
            result.append(
                Candidate(
                    name=f"{name}:choked",
                    family=cls.family,
                    folds=folds,
                    below300=choked["below300"],
                    below400=choked["below400"],
                    below500=choked["below500"],
                    decay_ms=CHOKE_MS,
                    tail125_db=choked["tail125_db"],
                    choked=True,
                )
            )
            excluded[name] = f"tail masks the next stroke ({stats['tail125_db']:.1f} dB at 125 ms, decay {stats['decay40_ms'] / 1000:.1f} s); replaced by `{name}:choked`"
            kit_report.append(report | {"decision": f"choked to {CHOKE_MS:.0f} ms"})
            continue
        result.append(
            Candidate(
                name=name,
                family=cls.family,
                folds=folds,
                below300=stats["below300"],
                below400=stats["below400"],
                below500=stats["below500"],
                decay_ms=stats["decay40_ms"],
                tail125_db=stats["tail125_db"],
            )
        )
        if cls.family in KIT_FAMILIES:
            kit_report.append(report | {"decision": "candidate"})
    return result, claves, excluded, kit_report


def run_jobs(pool: ProcessPoolExecutor, fn, jobs: list[tuple]) -> list:
    return list(pool.map(fn, jobs, chunksize=1))


def stroke_data(pool, cands: list[Candidate], fold: int, split: str, condition: str, count: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    jobs, labels = [], []
    per_job = 25
    for ci, c in enumerate(cands):
        paths = c.folds[fold] if split == "test" else c.folds[1 - fold]
        for j in range(0, count, per_job):
            n = min(per_job, count - j)
            jobs.append((tuple(paths), condition, n, seed + ci * 1000 + j + fold * 7919 + (500 if split == "seen" else 0), None))
            labels.append(np.full(n, ci))
    feats = run_jobs(pool, render_strokes, jobs)
    return np.concatenate(feats), np.concatenate(labels)


def split_window(x: np.ndarray, window: float) -> np.ndarray:
    from strokelab.features import N_MELS, n_frames

    first = n_frames(WINDOWS[0]) * N_MELS
    return x[:, :first] if window == WINDOWS[0] else x[:, first:]


def make_model(kind: str):
    if kind == "logreg":
        return make_pipeline(StandardScaler(), LogisticRegression(C=0.05, max_iter=3000))
    return make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(256,), alpha=1e-3, early_stopping=True, max_iter=300, random_state=0))


def restricted_confusion(proba: np.ndarray, truth: np.ndarray, subset: list[int]) -> np.ndarray:
    sub = np.asarray(subset)
    lookup = np.full(proba.shape[1], -1)
    lookup[sub] = np.arange(len(sub))
    local_truth = lookup[truth]
    mask = local_truth >= 0
    pred = np.argmax(proba[mask][:, sub], axis=1)
    conf = np.zeros((len(sub), len(sub)))
    np.add.at(conf, (local_truth[mask], pred), 1)
    return conf / np.maximum(conf.sum(axis=1, keepdims=True), 1)


def max_pair(conf: np.ndarray) -> float:
    off = conf.copy()
    np.fill_diagonal(off, 0)
    return float(off.max()) if len(conf) > 1 else 0.0


def select_sets(proba: np.ndarray, truth: np.ndarray, n_classes: int, targets: tuple[int, ...]) -> dict:
    current = list(range(n_classes))
    best_by_size: dict[int, list[int]] = {}
    largest_ok = None
    while len(current) >= 2:
        conf = restricted_confusion(proba, truth, current)
        if largest_ok is None and max_pair(conf) < 0.01:
            largest_ok = list(current)
        best_by_size[len(current)] = list(current)
        off = conf.copy()
        np.fill_diagonal(off, 0)
        involvement = off.sum(axis=0) + off.sum(axis=1)
        current.pop(int(np.argmax(involvement)))
    refined = {}
    for k in targets:
        if k not in best_by_size:
            continue
        subset = best_by_size[k]

        def score(s: list[int]) -> tuple[float, float]:
            c = restricted_confusion(proba, truth, s)
            return (max_pair(c), -float(np.mean(np.diag(c))))

        best = score(subset)
        improved = True
        while improved:
            improved = False
            outside = [c for c in range(n_classes) if c not in subset]
            for i in range(len(subset)):
                for o in outside:
                    trial = subset[:i] + [o] + subset[i + 1 :]
                    s = score(trial)
                    if s < best:
                        subset, best, improved = trial, s, True
                        break
                if improved:
                    break
        refined[k] = sorted(subset)
    return {"largest_under_1pct": sorted(largest_ok) if largest_ok else [], "sets": refined}


def make_score(proba: np.ndarray, truth: np.ndarray):
    def score(subset: list[int]) -> tuple[float, float]:
        conf = restricted_confusion(proba, truth, subset)
        return (max_pair(conf), -float(np.mean(np.diag(conf))))

    return score


def grow_and_refine(score, start: list[int], pool_idx: list[int], k: int, frozen: set[int]) -> list[int]:
    subset = list(start)
    while len(subset) < k:
        _, pick = min((score(subset + [c]), c) for c in pool_idx if c not in subset)
        subset.append(pick)
    best = score(subset)
    improved = True
    while improved:
        improved = False
        for i in range(len(subset)):
            if subset[i] in frozen:
                continue
            for o in pool_idx:
                if o in subset:
                    continue
                trial = subset[:i] + [o] + subset[i + 1 :]
                trial_score = score(trial)
                if trial_score < best:
                    subset, best, improved = trial, trial_score, True
                    break
            if improved:
                break
    return sorted(subset)


def kit_led_sets(proba: np.ndarray, truth: np.ndarray, cands: list[Candidate], plan: dict[int, int]) -> dict[int, dict]:
    score = make_score(proba, truth)
    kit_idx = [i for i, c in enumerate(cands) if c.is_kit]
    by_family: dict[str, list[int]] = defaultdict(list)
    for i in kit_idx:
        by_family[cands[i].family].append(i)
    core_families = [f for f in ("kick", "snare", "hihat") if by_family.get(f)]
    core = list(min(itertools.product(*[by_family[f] for f in core_families]), key=lambda combo: score(list(combo))))
    everything = list(range(len(cands)))
    out = {}
    for k, forced in plan.items():
        kit = grow_and_refine(score, core, kit_idx, forced, frozen=set(core))
        out[k] = {"forced": kit, "set": grow_and_refine(score, kit, everything, k, frozen=set(kit))}
    return out


def per_class_for(parts: list, cands: list[Candidate]) -> dict[str, float]:
    proba = np.concatenate([p for p, _ in parts])
    truth = np.concatenate([t for _, t in parts])
    pred = np.argmax(proba, axis=1)
    return {c.name: float(np.mean(pred[truth == i] == i)) for i, c in enumerate(cands)}


def template_eval(pool, cands: list[Candidate], fold: int, condition: str, sessions: int, seed: int, window: float) -> float:
    correct = total = 0
    for s in range(sessions):
        session = channel_for(condition, np.random.default_rng(seed + s))
        base = seed + s * 100003
        calib = np.concatenate(run_jobs(pool, render_strokes, [(tuple(c.folds[1 - fold]), condition, 1, base + ci, session) for ci, c in enumerate(cands)]))
        tests = run_jobs(pool, render_strokes, [(tuple(c.folds[fold]), condition, 3, base + 50000 + ci, session) for ci, c in enumerate(cands)])
        templates = split_window(calib, window)
        templates = (templates - templates.mean(axis=1, keepdims=True)) / (templates.std(axis=1, keepdims=True) + 1e-9)
        for ci, t in enumerate(tests):
            x = split_window(t, window)
            x = (x - x.mean(axis=1, keepdims=True)) / (x.std(axis=1, keepdims=True) + 1e-9)
            pred = np.argmax(x @ templates.T, axis=1)
            correct += int(np.sum(pred == ci))
            total += len(pred)
    return correct / total


def coexistence(pool, cands: list[Candidate], subset: list[int], claves: list[str], quick: bool, seed: int) -> dict:
    clave_folds = [claves[0::2], claves[1::2]]
    results = {}
    n_train = 40 if quick else 160
    n_test = 10 if quick else 50
    for mode in ("reserved", "overlay"):
        for clave_db in (0.0, -6.0):
            train_paths = [tuple(cands[i].folds[1]) for i in subset]
            test_paths = [tuple(cands[i].folds[0]) for i in subset]
            jobs = [(train_paths, tuple(clave_folds[1]), mode, clave_db, "train", 10, seed + j) for j in range(n_train // 10)]
            parts = run_jobs(pool, render_phrases, jobs)
            x = np.concatenate([p[0] for p in parts])
            y = np.concatenate([p[1] for p in parts])
            f = np.concatenate([p[2] for p in parts])
            detector = make_model("logreg").fit(x, f)
            has_data = y >= 0
            data_model = make_model("logreg").fit(x[has_data], y[has_data])
            for condition in ("digital", "air30", "air20", "air10", "air20-codec"):
                jobs = [(test_paths, tuple(clave_folds[0]), mode, clave_db, condition, 10, seed + 77777 + j) for j in range(n_test // 10)]
                parts = run_jobs(pool, render_phrases, jobs)
                xt = np.concatenate([p[0] for p in parts])
                yt = np.concatenate([p[1] for p in parts])
                ft = np.concatenate([p[2] for p in parts])
                hit = detector.predict(xt).astype(bool)
                cycles = hit.reshape(-1, 16)
                truth_cycles = ft.reshape(-1, 16)
                exact = float(np.mean(np.all(cycles == truth_cycles, axis=1)))
                entry = {
                    "hit_rate": float(np.mean(hit[ft])),
                    "false_alarm_rate": float(np.mean(hit[~ft])),
                    "cycle_exact": exact,
                }
                dmask = yt >= 0
                pred = data_model.predict(xt[dmask])
                entry["data_acc_with_clave"] = float(np.mean(pred[ft[dmask]] == yt[dmask][ft[dmask]])) if np.any(ft[dmask]) else None
                entry["data_acc_without_clave"] = float(np.mean(pred[~ft[dmask]] == yt[dmask][~ft[dmask]]))
                results[f"{mode}|{clave_db:+.0f}dB|{condition}"] = entry
                logger.info("coexistence %s %s dB %s: %s", mode, clave_db, condition, entry)
    return results


def evaluate_subset(pool, cands, subset, counts, seed, window, kind) -> dict:
    sub = [cands[i] for i in subset]
    per_condition: dict[tuple[str, str], list] = defaultdict(list)
    for fold in (0, 1):
        x, y = stroke_data(pool, sub, fold, "train", "train", counts["train"], seed + 11)
        model = make_model(kind).fit(split_window(x, window), y)
        for ci, cond in enumerate(CONDITIONS):
            for split in ("test", "seen"):
                xt, yt = stroke_data(pool, sub, fold, split, cond, counts["test"], seed + 23 + 101 * ci + (5 if split == "seen" else 0))
                per_condition[(cond, split)].append((model.predict_proba(split_window(xt, window)), yt))
    out: dict[str, dict] = {}
    for (cond, split), parts in per_condition.items():
        proba = np.concatenate([p for p, _ in parts])
        truth = np.concatenate([t for _, t in parts])
        conf = restricted_confusion(proba, truth, list(range(len(sub))))
        off = conf.copy()
        np.fill_diagonal(off, 0)
        worst = np.dstack(np.unravel_index(np.argsort(off.ravel())[::-1][:3], off.shape))[0]
        entry = out.setdefault(cond, {})
        entry[f"{split}_accuracy"] = float(np.mean(np.diag(conf)))
        entry[f"{split}_max_pair"] = max_pair(conf)
        entry[f"{split}_worst_pairs"] = [(sub[i].name, sub[j].name, float(off[i, j])) for i, j in worst if off[i, j] > 0]
        entry[f"{split}_per_class"] = {c.name: float(conf[i, i]) for i, c in enumerate(sub)}
        entry["n"] = int(len(truth))
    return out


def per_class_accuracy(proba: np.ndarray, truth: np.ndarray, cands: list[Candidate]) -> list[tuple[str, float, str]]:
    pred = np.argmax(proba, axis=1)
    rows = []
    for ci, c in enumerate(cands):
        mask = truth == ci
        wrong = pred[mask][pred[mask] != ci]
        top = cands[int(np.bincount(wrong).argmax())].name if len(wrong) else "—"
        rows.append((c.name, float(np.mean(pred[mask] == ci)), top))
    return sorted(rows, key=lambda r: -r[1])


def write_report(path: Path, command: str, ctx: dict) -> None:
    lines = [
        "# Scorecard — stroke separability and clave coexistence (simulated channel)",
        "",
        f"> **Generated artifact** — produced by `{command}` on {ctx['date']}. Written once, never",
        "> hand-edited; re-running writes a new dated file.",
        "",
        f"Run time {ctx['minutes']:.1f} min · seed {ctx['seed']} · {'QUICK smoke run' if ctx['quick'] else 'full run'} · "
        f"{ctx['n_files']} VCSL files · {len(ctx['candidates'])} candidate data strokes"
        + (f" restricted to the families {', '.join(ctx['families'])}" if ctx["families"] else "")
        + " · claves held out for the timeline.",
        "",
        "## Method",
        "",
        "- Each test sound comes from a VCSL take the model never trained on (two folds split by take; near-identical takes kept together).",
        f"- Every example is rendered at the operating rate: a previous stroke {int(SPACING_S * 1000)} ms ±15 ms earlier (85% of examples), random velocity, ±2 ms onset-estimate jitter.",
        "- Channel: resonant speaker high-pass (300, 500 or 800 Hz ±10%), low-pass 8–12 kHz, soft clipping; synthetic room (RT60 0.2–0.8 s, DRR 0–12 dB); pink or babble noise; mic high-pass 80–150 Hz; random gain; 16-bit; 30% of examples through Opus 16/24 kbps or AAC 32/48 kbps (all of them in `air20-codec`).",
        f"- Features: 40-band log-mel, {', '.join(f'{w:.0f}' for w in WINDOWS)} ms windows from 5 ms before the onset, gain-normalised.",
        f"- Training: {ctx['counts']['train']} renders per stroke per fold under a mixed channel; testing: {ctx['counts']['test']} per stroke per fold per condition.",
        "",
        "## Model comparison (all candidates)",
        "",
        "| Model | Window | " + " | ".join(CONDITIONS) + " |",
        "|---|---|" + "---|" * len(CONDITIONS),
    ]
    for key, accs in ctx["model_table"].items():
        kind, window = key.split("@")
        lines.append(f"| {kind} | {window} ms | " + " | ".join(f"{accs[c]:.3f}" for c in CONDITIONS) + " |")
    lines += [
        "",
        f"Nearest-template baseline (one calibration render per stroke per session, same channel; {ctx['template_window']:.0f} ms window): "
        + ", ".join(f"{c} {a:.3f}" for c, a in ctx["template"].items())
        + ".",
        "",
        f"Chosen model for selection: **{ctx['chosen']}**.",
        "",
        "## Selected stroke sets",
        "",
        f"Selection condition `{SELECT_CONDITION}` (20 dB SNR, mixed speakers and rooms, 30% codec). Largest set with every pairwise confusion under 1% "
        f"(restricted-posterior estimate): **{len(ctx['largest'])} strokes**.",
        "",
    ]
    def set_block(title: str, info: dict) -> list[str]:
        block = [
            f"### {title}",
            "",
            "Members: " + ", ".join(f"`{n}`" for n in info["members"]),
            "",
            f"Kit sounds in the set: {info['kit_count']}.",
            "",
        ]
        if "forced" in info:
            block += ["Forced kit sounds: " + ", ".join(f"`{n}`" for n in info["forced"]), ""]
        return block

    for k, info in ctx["final_sets"].items():
        lines += set_block(f"{k} strokes", info)
        lines += [
            f"Median share of energy below 400 Hz across members: {info['below400']:.2f}. Members with more than half their energy below 400 Hz: {info['lf_members']}.",
            "",
            "Retrained on these strokes only. *Held-out takes*: test sounds from takes the model never saw. *Seen takes*: the training takes through fresh channel, room, noise, neighbour and timing draws, which is the deployed case of a fixed sample set.",
            "",
            "| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen | n per column |",
            "|---|---|---|---|---|---|---|",
        ]
        for cond, r in info["eval"].items():
            pairs = "; ".join(f"{a} → {b} {v:.3f}" for a, b, v in r["test_worst_pairs"]) or "none"
            lines.append(
                f"| {cond} | {r['test_accuracy']:.4f} | {r['test_max_pair']:.4f} | {pairs} | {r['seen_accuracy']:.4f} | {r['seen_max_pair']:.4f} | {r['n']} |"
            )
        lines.append("")
    if ctx.get("kit"):
        lines += kit_sections(ctx, set_block)
    lines += [
        "## Per-stroke accuracy, all candidates",
        "",
        f"Chosen model, `{SELECT_CONDITION}`, held-out takes, all {len(ctx['candidates'])} candidates competing. Low scores mostly mean a near-twin exists in the pool, not that the stroke is unusable.",
        "",
        "| Stroke | Accuracy | Most often mistaken for |",
        "|---|---|---|",
    ]
    lines += [f"| `{n}` | {a:.3f} | `{t}` |" for n, a, t in ctx["per_class"]]
    lines += [
        "",
        "## Clave timeline coexistence",
        "",
        f"Son clave (slots {', '.join(map(str, SON_CLAVE))} of 16) over the {ctx['coexist_label']}. "
        "`reserved`: data strokes never fall on clave slots; `overlay`: data strokes on every slot, claves on top. Claves played at 0 dB or −6 dB relative to data strokes. "
        "Detector: logistic regression on the 50 ms window at each slot. `cycle exact` = every one of 16 slot decisions in a cycle right.",
        "",
        "| Mode | Clave level | Condition | Hit rate | False alarms | Cycle exact | Data acc. on clave slots | Data acc. elsewhere |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for key, r in ctx["coexistence"].items():
        mode, level, cond = key.split("|")
        with_clave = "—" if r["data_acc_with_clave"] is None else f"{r['data_acc_with_clave']:.3f}"
        lines.append(
            f"| {mode} | {level} | {cond} | {r['hit_rate']:.4f} | {r['false_alarm_rate']:.4f} | {r['cycle_exact']:.3f} | {with_clave} | {r['data_acc_without_clave']:.3f} |"
        )
    lines += [
        "",
        "## Samples",
        "",
        "Excluded from candidates: " + ", ".join(f"`{n}` ({why})" for n, why in ctx["excluded"].items()) + ".",
        "",
        "Near-identical takes (correlation ≥ 0.995, kept in one fold): " + ("; ".join(f"`{a}` ≈ `{b}` ({s})" for a, b, s in ctx["dupes"]) or "none") + ".",
        "",
        "Flagged files:",
        "",
    ]
    lines += [f"- `{f}`: {why}" for f, why in ctx["defects"]]
    lines += [
        "",
        "Conga articulation evidence (medians):",
        "",
        "| Drum | HitN pitch | HitFM pitch | HitN centroid | HitFM centroid | HitN decay | HitFM decay |",
        "|---|---|---|---|---|---|---|",
    ]
    for e in ctx["conga"]:
        lines.append(
            f"| {e['drum']} | {e['HitN_pitch_hz']:.0f} Hz | {e['HitFM_pitch_hz']:.0f} Hz | {e['HitN_centroid_hz']:.0f} Hz | {e['HitFM_centroid_hz']:.0f} Hz | {e['HitN_decay40_ms']:.0f} ms | {e['HitFM_decay40_ms']:.0f} ms |"
        )
    lines += [
        "",
        "Per-class medians:",
        "",
        "| Stroke | Takes | Decay to −40 dB | Centroid | <200 Hz | <400 Hz | Dominant pitch |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, s in ctx["summary"].items():
        lines.append(
            f"| `{name}` | {s['takes']:.0f} | {s['decay40_ms']:.0f} ms | {s['centroid_hz']:.0f} Hz | {s['below200']:.2f} | {s['below400']:.2f} | {s['pitch_hz']:.0f} Hz |"
        )
    lines += [
        "",
        "## Limits of this evidence",
        "",
        "- Simulated channel only. Real speakers, rooms, microphones and browser capture processing are measured by the hardware test (runbooks/Hardware channel test.md).",
        "- Train and test takes come from the same VCSL sessions, instruments and microphones; real variety is wider.",
        "- Pairwise confusion under 1% is estimated from a few hundred test sounds per stroke, so a pair at 0.5% and one at 1.5% are not reliably distinguished.",
        "- The playback samples are fixed, so this is the easy case for the decoder; nothing here applies to a human playing.",
        "",
    ]
    path.write_text("\n".join(lines))


def kit_sections(ctx: dict, set_block) -> list[str]:
    lines = [
        "## Kit-led stroke sets",
        "",
        "A core of one kick, one snare and one hi-hat is chosen as the most separable combination, grown to the forced number of kit sounds from the kit pool, "
        "then filled from the whole pool. The cost is against the unconstrained set of the same size above.",
        "",
        "| Size | Forced kit | Kit sounds | air20 held-out (kit-led / unconstrained) | air20 seen (kit-led / unconstrained) | air10 held-out (kit-led / unconstrained) | Worst pair air20 held-out (kit-led / unconstrained) |",
        "|---|---|---|---|---|---|---|",
    ]
    for k, info in ctx["kit_sets"].items():
        base = ctx["final_sets"].get(k)
        e, b = info["eval"], (base or {}).get("eval", {})

        def pair(cond: str, key: str) -> str:
            other = b.get(cond, {}).get(key)
            return f"{e[cond][key]:.4f} / " + ("—" if other is None else f"{other:.4f}")

        lines.append(
            f"| {k} | {len(info['forced'])} | {info['kit_count']} | {pair('air20', 'test_accuracy')} | {pair('air20', 'seen_accuracy')} | {pair('air10', 'test_accuracy')} | {pair('air20', 'test_max_pair')} |"
        )
    lines.append("")
    for k, info in ctx["kit_sets"].items():
        lines += set_block(f"Kit-led, {k} strokes", info)
        lines += [
            "| Condition | Accuracy, held-out takes | Worst pair, held-out | Worst pairs, held-out | Accuracy, seen takes | Worst pair, seen |",
            "|---|---|---|---|---|---|",
        ]
        for cond, r in info["eval"].items():
            pairs = "; ".join(f"{a} → {b} {v:.3f}" for a, b, v in r["test_worst_pairs"]) or "none"
            lines.append(f"| {cond} | {r['test_accuracy']:.4f} | {r['test_max_pair']:.4f} | {pairs} | {r['seen_accuracy']:.4f} | {r['seen_max_pair']:.4f} |")
        lines.append("")
    info = ctx["candidate_info"]
    biggest = ctx["kit_sets"][max(ctx["kit_sets"])] if ctx["kit_sets"] else None
    lines += [
        "## Kicks and toms: dependence on low frequencies",
        "",
        "Share of each stroke's energy (first 300 ms) below 300 and 500 Hz, and accuracy on held-out takes at 20 dB with the speaker high-pass fixed at 300 Hz versus 800 Hz. "
        "*All candidates*: the chosen model with every candidate competing. *Kit-led set*: retrained on the largest kit-led set, where the stroke is a member.",
        "",
        "| Stroke | <300 Hz | <500 Hz | All candidates, hp300 | All candidates, hp800 | Kit-led set, hp300 | Kit-led set, hp800 |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, meta in info.items():
        if meta["family"] not in {"kick", "tom"}:
            continue
        member = biggest and name in biggest["members"]
        k300 = f"{biggest['eval']['air20-hp300']['test_per_class'][name]:.3f}" if member else "—"
        k800 = f"{biggest['eval']['air20-hp800']['test_per_class'][name]:.3f}" if member else "—"
        lines.append(
            f"| `{name}` | {meta['below300']:.2f} | {meta['below500']:.2f} | {ctx['lf_all']['air20-hp300'][name]:.3f} | {ctx['lf_all']['air20-hp800'][name]:.3f} | {k300} | {k800} |"
        )
    lines += [
        "",
        "## Kit sounds: decay and masking",
        "",
        f"A stroke masks the next one at 125 ms spacing when its envelope 125 ms after the peak is above {MASK_DB:.0f} dB relative to the peak, or it decays for more than {SUSTAIN_MS / 1000:.1f} s. "
        f"Masking kit sounds are replaced by a choked version: the first {CHOKE_MS:.0f} ms with a 30 ms fade, as a gated or hand-choked kit sound.",
        "",
        "| Kit sound | Takes | Decay to −40 dB | Level at 125 ms | <300 Hz | <500 Hz | Decision |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in ctx["kit_report"]:
        lines.append(
            f"| `{r['name']}` | {r['takes']} | {r['decay40_ms']:.0f} ms | {r['tail125_db']:.1f} dB | {r['below300']:.2f} | {r['below500']:.2f} | {r['decision']} |"
        )
    lines.append("")
    return lines


def report_path(today: str, slug: str) -> Path:
    path = EVALS / f"{today}-{slug}.md"
    n = 2
    while path.exists():
        path = EVALS / f"{today}-{slug}-{n}.md"
        n += 1
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--seed", type=int, default=20261127)
    parser.add_argument("--families", default="")
    parser.add_argument("--kit", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    started = time.time()
    counts = {"train": 40, "test": 20} if args.quick else {"train": 150, "test": 100}
    rows = characterise.measure_all()
    dupes = characterise.duplicates()
    defects = characterise.defects(rows)
    cands, claves, excluded, kit_report = usable_candidates(rows, dupes, defects, kit=args.kit)
    families = [f for f in args.families.split(",") if f]
    if families:
        cands = [c for c in cands if c.name.split(":")[0] in families]
    logger.info("%d candidates, %d clave takes", len(cands), len(claves))
    prev_pool = [spec for c in cands for spec in c.specs] + claves
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init, initargs=(prev_pool, args.seed)) as pool:
        model_table: dict[str, dict[str, float]] = {}
        probas: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
        for fold in (0, 1):
            x, y = stroke_data(pool, cands, fold, "train", "train", counts["train"], args.seed + 1)
            logger.info("fold %d train %s", fold, x.shape)
            tests = {cond: stroke_data(pool, cands, fold, "test", cond, counts["test"], args.seed + 2 + i) for i, cond in enumerate(CONDITIONS)}
            for kind in ("logreg", "mlp"):
                for w in WINDOWS:
                    model = make_model(kind).fit(split_window(x, w), y)
                    for cond, (xt, yt) in tests.items():
                        probas[f"{kind}@{w:.0f}"][cond].append((model.predict_proba(split_window(xt, w)), yt))
                    logger.info("fold %d %s@%.0f done", fold, kind, w)
        for key, conds in probas.items():
            model_table[key] = {}
            for cond, parts in conds.items():
                proba = np.concatenate([p for p, _ in parts])
                truth = np.concatenate([t for _, t in parts])
                model_table[key][cond] = float(np.mean(np.argmax(proba, axis=1) == truth))
            logger.info("%s %s", key, model_table[key])
        chosen = max(model_table, key=lambda k: model_table[k][SELECT_CONDITION])
        kind, window = chosen.split("@")[0], float(chosen.split("@")[1])
        sel_proba = np.concatenate([p for p, _ in probas[chosen][SELECT_CONDITION]])
        sel_truth = np.concatenate([t for _, t in probas[chosen][SELECT_CONDITION]])
        selection = select_sets(sel_proba, sel_truth, len(cands), (16, 12, 8))
        per_class = per_class_accuracy(sel_proba, sel_truth, cands)
        logger.info("largest under 1%%: %d", len(selection["largest_under_1pct"]))
        template_window = window
        template = {cond: template_eval(pool, cands, 0, cond, 4 if args.quick else 12, args.seed + 3, template_window) for cond in ("digital", "air20", "air10")}
        logger.info("template %s", template)
        def describe(subset: list[int], seed: int, forced: list[int] | None = None) -> dict:
            members = [cands[i] for i in subset]
            info = {
                "indices": subset,
                "members": [c.name for c in members],
                "kit_count": sum(c.is_kit for c in members),
                "below400": float(np.median([c.below400 for c in members])),
                "lf_members": sum(c.below400 > 0.5 for c in members),
                "eval": evaluate_subset(pool, cands, subset, counts, seed, window, kind),
            }
            if forced is not None:
                info["forced"] = [cands[i].name for i in forced]
            return info

        final_sets = {}
        for k, subset in selection["sets"].items():
            final_sets[k] = describe(subset, args.seed + 5 + k)
            logger.info("set %d (kit %d): %s", k, final_sets[k]["kit_count"], {c: (round(v["test_accuracy"], 4), round(v["seen_accuracy"], 4)) for c, v in final_sets[k]["eval"].items()})
        kit_sets: dict[int, dict] = {}
        lf_all: dict[str, dict[str, float]] = {}
        if args.kit:
            for k, plan in kit_led_sets(sel_proba, sel_truth, cands, {16: 6, 12: 6, 8: 4}).items():
                kit_sets[k] = describe(plan["set"], args.seed + 50 + k, plan["forced"])
                logger.info("kit-led %d (forced %s): %s", k, kit_sets[k]["forced"], {c: (round(v["test_accuracy"], 4), round(v["seen_accuracy"], 4)) for c, v in kit_sets[k]["eval"].items()})
            for cond in ("air20-hp300", "air20-hp800"):
                lf_all[cond] = per_class_for(probas[chosen][cond], cands)
        coexist_sets = kit_sets or final_sets
        coexist_k = max(coexist_sets) if coexist_sets else 0
        coexist = coexistence(pool, cands, coexist_sets[coexist_k]["indices"], claves, args.quick, args.seed + 9) if coexist_sets else {}
    today = dt.date.today().isoformat()
    ctx = {
        "date": today,
        "minutes": (time.time() - started) / 60,
        "seed": args.seed,
        "families": families,
        "quick": args.quick,
        "n_files": len(rows),
        "candidates": [c.name for c in cands],
        "counts": counts,
        "model_table": model_table,
        "template": template,
        "template_window": template_window,
        "chosen": chosen,
        "per_class": per_class,
        "largest": [cands[i].name for i in selection["largest_under_1pct"]],
        "final_sets": final_sets,
        "coexist_set_size": coexist_k,
        "coexist_label": ("kit-led " if kit_sets else "") + f"{coexist_k}-stroke set",
        "kit": args.kit,
        "kit_sets": kit_sets,
        "kit_report": kit_report,
        "lf_all": lf_all,
        "candidate_info": {c.name: {"family": c.family, "specs": c.specs, "below300": c.below300, "below500": c.below500, "choked": c.choked} for c in cands},
        "coexistence": coexist,
        "excluded": excluded,
        "dupes": dupes,
        "defects": defects,
        "conga": characterise.conga_articulation(rows),
        "summary": characterise.class_summary(rows),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("results.json" if not families else "results-families.json")).write_text(json.dumps({k: v for k, v in ctx.items() if k not in {"summary"}}, indent=1, default=str))
    command = "uv run --project utils/strokelab python -m strokelab.experiment" + (" --quick" if args.quick else "") + (f" --families {args.families}" if families else "") + (" --kit" if args.kit else "")
    if args.quick:
        write_report(OUT / "quick-report.md", command, ctx)
        logger.info("quick report: %s", OUT / "quick-report.md")
    else:
        path = report_path(today, "stroke-separability" + ("-drums" if families else "") + ("-kit" if args.kit else ""))
        write_report(path, command, ctx)
        logger.info("report: %s", path)


if __name__ == "__main__":
    main()
