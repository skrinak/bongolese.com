"""Measure every fetched VCSL sample and flag duplicates and defects.

Run from the repository root after strokelab.fetch:

    uv run --project utils/strokelab python -m strokelab.characterise

Writes samples.json in the scratch/strokelab directory and logs a per-class summary. The
experiment (strokelab.experiment) calls the same functions and puts the
results in its generated report.
"""

from __future__ import annotations

import json
import logging
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve

from strokelab.fetch import REPO_ROOT
from strokelab.samples import SR, catalogue, envelope, load_mono, measure

logger = logging.getLogger(__name__)

OUT = REPO_ROOT / "scratch" / "strokelab"


def measure_all() -> list[dict]:
    return [measure(sample) for sample in catalogue()]


def duplicates(threshold: float = 0.995) -> list[tuple[str, str, float]]:
    samples = catalogue()
    n = int(0.3 * SR)
    clips = []
    for sample in samples:
        x = load_mono(sample.path)[:n]
        x = np.pad(x, (0, n - len(x)))
        norm = np.linalg.norm(x)
        clips.append(x / norm if norm > 0 else x)
    lag = int(0.005 * SR)
    found = []
    for i in range(len(samples)):
        for j in range(i + 1, len(samples)):
            if samples[i].family != samples[j].family:
                continue
            corr = fftconvolve(clips[i], clips[j][::-1], mode="full")
            centre = n - 1
            score = float(np.abs(corr[centre - lag : centre + lag + 1]).max())
            if score >= threshold:
                found.append((samples[i].rel, samples[j].rel, round(score, 4)))
    return found


def defects(rows: list[dict]) -> list[tuple[str, str]]:
    flagged = []
    for row in rows:
        reasons = []
        if row["clipped_samples"] > 0:
            reasons.append(f"{row['clipped_samples']} clipped samples")
        if row["sr"] != SR:
            reasons.append(f"sample rate {row['sr']}")
        if row["lead_silence_ms"] > 100:
            reasons.append(f"{row['lead_silence_ms']} ms leading silence")
        if row["peak_dbfs"] < -45:
            reasons.append(f"near-silent: peak {row['peak_dbfs']} dBFS")
        if row["duration_s"] < 0.06:
            reasons.append("shorter than 60 ms")
        path = REPO_ROOT / "scratch" / "vcsl" / row["file"]
        x = load_mono(path)
        env = envelope(x, SR, 5.0)
        if len(env) > 10 and env[-int(0.01 * SR) :].max() > 0.05 * env.max():
            reasons.append("tail cut off (end still above -26 dB)")
        if reasons:
            flagged.append((row["file"], "; ".join(reasons)))
    return flagged


def class_summary(rows: list[dict]) -> dict[str, dict[str, float]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["stroke"]].append(row)
    summary = {}
    keys = ("decay40_ms", "tail125_db", "centroid_hz", "below200", "below300", "below400", "below500", "pitch_hz", "attacks", "duration_s")
    for stroke, members in sorted(grouped.items()):
        summary[stroke] = {"takes": len(members)} | {k: float(np.median([m[k] for m in members])) for k in keys}
    return summary


def conga_articulation(rows: list[dict]) -> list[dict]:
    result = []
    for drum in ("Quinto", "Conga", "Tumba"):
        entry: dict[str, float | str] = {"drum": drum}
        for kind in ("HitN", "HitFM"):
            members = [r for r in rows if r["stroke"].startswith(f"conga:{drum}_{kind}")]
            for key in ("decay40_ms", "centroid_hz", "pitch_hz", "below400", "attacks"):
                entry[f"{kind}_{key}"] = float(np.median([m[key] for m in members]))
        result.append(entry)
    return result


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    rows = measure_all()
    OUT.mkdir(parents=True, exist_ok=True)
    Path(OUT / "samples.json").write_text(json.dumps(rows, indent=1))
    for stroke, s in class_summary(rows).items():
        logger.info(
            "%-34s n=%d decay=%5.0fms centroid=%5.0fHz <200=%.2f <400=%.2f pitch=%6.1f attacks=%.0f dur=%.2fs",
            stroke, s["takes"], s["decay40_ms"], s["centroid_hz"], s["below200"], s["below400"], s["pitch_hz"], s["attacks"], s["duration_s"],
        )
    for entry in conga_articulation(rows):
        logger.info("%s", entry)
    for item in defects(rows):
        logger.info("DEFECT %s: %s", *item)
    for a, b, score in duplicates():
        logger.info("DUPLICATE %.4f %s == %s", score, a, b)
    channels = sorted({r["channels"] for r in rows})
    rates = sorted({r["sr"] for r in rows})
    logger.info("channels=%s sample_rates=%s files=%d", channels, rates, len(rows))


if __name__ == "__main__":
    main()
