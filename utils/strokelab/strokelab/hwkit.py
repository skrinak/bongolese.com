"""Hardware channel test: render a test file, then analyse a speaker-to-mic recording of it.

Run from the repository root. The full procedure is in
runbooks/Hardware channel test.md.

    uv run --project utils/strokelab python -m strokelab.hwkit render
    uv run --project utils/strokelab python -m strokelab.hwkit selftest
    uv run --project utils/strokelab python -m strokelab.hwkit analyse --recording PATH --device "LABEL"

render writes bongolese-hwtest.wav and its manifest bongolese-hwtest.json to
the scratch/strokelab/hwtest directory: a start marker, a log sine sweep from 50 Hz to 16 kHz,
every candidate stroke (and the claves) several times with gaps, a phrase at 8
strokes per second over a son clave timeline, and an end marker. The stroke
list comes from the results.json that strokelab.experiment writes (the latest
run, which after the D4 decision is the --kit run); without it, every hand
percussion candidate is used. The phrase uses the kit-led 12-stroke set when
there is one, otherwise the 12-stroke set; --phrase-set set16, kit8 and so on
override it. Choked kit sounds are rendered choked, as the app will play them.

analyse accepts any format ffmpeg can read (for example a Voice Memos .m4a),
finds both markers, corrects clock drift, and writes
decisions/evals/<date>-hardware-<device>.md with the device frequency response,
per-stroke confusion calibrated from the first repetition of each stroke, and
clave detection in the phrase.

selftest renders the file, passes it through the simulated channel with a
time offset and clock drift, and runs the analysis on that, to check the
tooling before a real recording.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, resample_poly

from strokelab import characterise
from strokelab.channel import NoiseBank, apply_codec, sample_channel, transmit
from strokelab.features import logmel
from strokelab.fetch import REPO_ROOT
from strokelab.samples import SR, classes, load_take

logger = logging.getLogger(__name__)

OUT = REPO_ROOT / "scratch" / "strokelab" / "hwtest"
RESULTS = REPO_ROOT / "scratch" / "strokelab" / "results.json"
EVALS = REPO_ROOT / "decisions" / "evals"
SWEEP_F1, SWEEP_F2, SWEEP_S = 50.0, 16000.0, 6.0
SON_CLAVE = (0, 3, 6, 10, 12)
STEP = int(0.125 * SR)
BANDS = [50 * 2 ** (i / 3) for i in range(int(3 * np.log2(16000 / 50)) + 1)]


def marker() -> np.ndarray:
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f0, f1 = 1500.0, 6000.0
    phase = 2 * np.pi * (f0 * t + (f1 - f0) * t**2 / (2 * t[-1]))
    return 0.5 * np.sin(phase) * np.hanning(n)


def sweep() -> np.ndarray:
    n = int(SWEEP_S * SR)
    t = np.arange(n) / SR
    rate = np.log(SWEEP_F2 / SWEEP_F1)
    x = np.sin(2 * np.pi * SWEEP_F1 * SWEEP_S / rate * (np.exp(t * rate / SWEEP_S) - 1))
    fade = int(0.05 * SR)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    return 0.5 * x


def inverse_sweep() -> np.ndarray:
    x = sweep()
    t = np.arange(len(x)) / SR
    return x[::-1] * np.exp(-t * np.log(SWEEP_F2 / SWEEP_F1) / SWEEP_S)


def stroke_plan() -> tuple[list[str], dict[str, list[str]], dict[str, list[str]]]:
    if RESULTS.exists():
        data = json.loads(RESULTS.read_text())
        sets = {f"set{k}": v["members"] for k, v in data.get("final_sets", {}).items()}
        sets |= {f"kit{k}": v["members"] for k, v in data.get("kit_sets", {}).items()}
        specs = {name: meta["specs"] for name, meta in data.get("candidate_info", {}).items()}
        return list(data["candidates"]), sets, specs
    from strokelab.experiment import usable_candidates

    rows = characterise.measure_all()
    cands, _, _, _ = usable_candidates(rows, characterise.duplicates(), characterise.defects(rows))
    return [c.name for c in cands], {}, {c.name: c.specs for c in cands}


def canonical(stroke: str, specs: dict[str, list[str]]) -> str:
    options = specs.get(stroke) or [str(s.path) for s in classes()[stroke].samples]
    return max(sorted(options), key=lambda spec: float(np.abs(sf.read(spec.partition("#")[0])[0]).max()))


def clip(stroke: str, seconds: float, specs: dict[str, list[str]]) -> np.ndarray:
    x = load_take(canonical(stroke, specs))[: int(seconds * SR)].copy()
    fade = int(0.03 * SR)
    if len(x) > fade:
        x[-fade:] *= np.linspace(1, 0, fade)
    return 0.7 * x


def render(reps: int, phrase_set: str | None, seed: int) -> tuple[Path, Path]:
    strokes, sets, specs = stroke_plan()
    timeline = next(name for name in sorted(classes()) if name.startswith("claves:Claves1"))
    if phrase_set is None:
        phrase_set = "kit12" if "kit12" in sets else "set12"
    phrase_strokes = sets.get(phrase_set) or strokes[:12]
    rng = np.random.default_rng(seed)
    parts: list[np.ndarray] = []
    cursor = 0
    manifest: dict = {"sr": SR, "strokes": [], "phrase": [], "phrase_set": phrase_set, "timeline": timeline}

    def add(x: np.ndarray) -> int:
        nonlocal cursor
        at = cursor
        parts.append(x)
        cursor += len(x)
        return at

    def silence(seconds: float) -> None:
        add(np.zeros(int(seconds * SR)))

    silence(1.0)
    manifest["marker_start"] = add(marker())
    silence(0.75)
    manifest["noise_floor"] = [cursor, cursor + int(0.5 * SR)]
    silence(0.75)
    manifest["sweep"] = add(sweep())
    silence(1.0)
    for rep in range(reps):
        for stroke in [*strokes, timeline]:
            at = add(clip(stroke, 0.5, specs))
            manifest["strokes"].append({"stroke": stroke, "rep": rep, "at": at})
            silence(0.15)
    silence(1.0)
    cycles = 4
    phrase = np.zeros(STEP * 16 * cycles + SR)
    start = cursor
    for slot in range(16 * cycles):
        at = slot * STEP
        if slot % 16 in SON_CLAVE:
            x = clip(timeline, 0.4, specs)
            label = timeline
        else:
            label = phrase_strokes[int(rng.integers(0, len(phrase_strokes)))]
            x = clip(label, 0.6, specs)
        end = min(len(phrase), at + len(x))
        phrase[at:end] += x[: end - at]
        manifest["phrase"].append({"slot": slot, "stroke": label, "at": start + at})
    add(phrase)
    silence(0.5)
    manifest["marker_end"] = add(marker())
    silence(1.0)
    audio = np.concatenate(parts)
    audio *= 0.89 / np.abs(audio).max()
    OUT.mkdir(parents=True, exist_ok=True)
    wav = OUT / "bongolese-hwtest.wav"
    sf.write(str(wav), audio.astype(np.float32), SR, subtype="PCM_16")
    man = OUT / "bongolese-hwtest.json"
    manifest["duration_s"] = len(audio) / SR
    man.write_text(json.dumps(manifest, indent=1))
    logger.info("wrote %s (%.0f s, %d strokes x %d reps, phrase set %s) and %s", wav, len(audio) / SR, len(strokes) + 1, reps, phrase_set, man)
    return wav, man


def load_recording(path: Path) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "rec.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ac", "1", "-ar", str(SR), str(wav)], check=True)
        x, _ = sf.read(str(wav), dtype="float64")
    return x - x.mean()


def find_markers(x: np.ndarray, expected_gap: int) -> tuple[int, int]:
    m = marker()
    corr = np.abs(fftconvolve(x, m[::-1], mode="valid"))
    corr /= corr.max() + 1e-12
    order = np.argsort(corr)[::-1]
    peaks: list[int] = []
    for i in order:
        if corr[i] < 0.3 or len(peaks) >= 40:
            break
        if all(abs(int(i) - p) > len(m) for p in peaks):
            peaks.append(int(i))
    best = None
    for a in peaks:
        for b in peaks:
            if b <= a:
                continue
            ratio = (b - a) / expected_gap
            if abs(ratio - 1) < 0.01 and (best is None or corr[a] + corr[b] > corr[best[0]] + corr[best[1]]):
                best = (a, b)
    if best is None:
        raise RuntimeError("could not find both sync markers; check the recording covers the whole file and is not clipped")
    return best


def frequency_response(x: np.ndarray, at: int) -> list[tuple[float, float]]:
    inv = inverse_sweep()
    seg = x[at : at + len(inv) + SR]
    ref = sweep()
    ir = fftconvolve(seg, inv)
    ir_ref = fftconvolve(ref, inv)
    peak = int(np.argmax(np.abs(ir_ref)))
    win = slice(peak - int(0.005 * SR), peak + int(0.3 * SR))
    n = 1 << 16
    h = np.abs(np.fft.rfft(ir[win], n))
    h_ref = np.abs(np.fft.rfft(ir_ref[win], n))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    rel = 20 * np.log10((h + 1e-12) / (h_ref + 1e-12))
    bands = []
    for fc in BANDS:
        sel = (freqs >= fc / 2 ** (1 / 6)) & (freqs < fc * 2 ** (1 / 6))
        bands.append((fc, float(10 * np.log10(np.mean(10 ** (rel[sel] / 10))))))
    ref_level = float(np.median([v for f, v in bands if 1000 <= f <= 4000]))
    return [(f, v - ref_level) for f, v in bands]


def corner(bands: list[tuple[float, float]], drop: float) -> float | None:
    low = None
    for f, v in reversed([b for b in bands if b[0] <= 1000]):
        if v < -drop:
            break
        low = f
    return low


def hz(value: float | None) -> str:
    return "—" if value is None else f"{value:.0f} Hz"


def refine(x: np.ndarray, at: int) -> int:
    lo = max(0, at - int(0.025 * SR))
    seg = x[lo : at + int(0.06 * SR)]
    env = np.sqrt(np.convolve(seg**2, np.ones(int(0.001 * SR)) / int(0.001 * SR), mode="same"))
    return lo + int(np.argmax(env > 0.25 * env.max()))


def latency(x: np.ndarray, positions: list[int]) -> int:
    return int(np.median([refine(x, p) - p for p in positions]))


def standardise(f: np.ndarray) -> np.ndarray:
    return (f - f.mean(axis=-1, keepdims=True)) / (f.std(axis=-1, keepdims=True) + 1e-9)


def analyse(recording: Path, manifest_path: Path, device: str, out: Path | None) -> Path:
    man = json.loads(manifest_path.read_text())
    x = load_recording(recording)
    a, b = find_markers(x, man["marker_end"] - man["marker_start"])
    scale = (b - a) / (man["marker_end"] - man["marker_start"])
    drift_ppm = (scale - 1) * 1e6

    def mapped(pos: int) -> int:
        return int(round(a + (pos - man["marker_start"]) * scale))

    noise = x[mapped(man["noise_floor"][0]) : mapped(man["noise_floor"][1])]
    bands = frequency_response(x, mapped(man["sweep"]))
    offset = latency(x, [mapped(e["at"]) for e in man["strokes"]])
    feats: dict[str, list[np.ndarray]] = {}
    levels = []
    for entry in man["strokes"]:
        on = mapped(entry["at"]) + offset
        feats.setdefault(entry["stroke"], []).append(standardise(logmel(x, on, 50.0)))
        levels.append(float(np.sqrt(np.mean(x[on : on + int(0.05 * SR)] ** 2))))
    snr = 20 * np.log10(np.median(levels) / (np.sqrt(np.mean(noise**2)) + 1e-12))
    names = list(feats)
    templates = np.stack([feats[n][0] for n in names])

    def confusion(subset: list[str]) -> tuple[float, list[tuple[str, str, int]], int]:
        idx = [names.index(n) for n in subset if n in names]
        errors: dict[tuple[str, str], int] = {}
        correct = total = 0
        for i in idx:
            for f in feats[names[i]][1:]:
                pred = idx[int(np.argmax(templates[idx] @ f))]
                total += 1
                if pred == i:
                    correct += 1
                else:
                    key = (names[i], names[pred])
                    errors[key] = errors.get(key, 0) + 1
        worst = sorted(((k[0], k[1], v) for k, v in errors.items()), key=lambda r: -r[2])[:6]
        return correct / max(total, 1), worst, total

    strokes_only = [n for n in names if n != man["timeline"]]
    results = {"all candidates": confusion(strokes_only)}
    if RESULTS.exists():
        data = json.loads(RESULTS.read_text())
        for k, v in data.get("final_sets", {}).items():
            results[f"{k}-stroke set"] = confusion(v["members"])
        for k, v in data.get("kit_sets", {}).items():
            results[f"kit-led {k}-stroke set"] = confusion(v["members"])
    phrase_names = sorted({p["stroke"] for p in man["phrase"]} - {man["timeline"]})
    clave_t = templates[names.index(man["timeline"])]
    data_idx = [names.index(n) for n in phrase_names]
    hits = misses = false_alarms = data_ok = data_n = 0
    for p in man["phrase"]:
        f = standardise(logmel(x, mapped(p["at"]) + offset, 50.0))
        is_clave = p["slot"] % 16 in SON_CLAVE
        scores = templates[data_idx] @ f
        said_clave = float(clave_t @ f) > float(scores.max())
        if is_clave:
            hits += said_clave
            misses += not said_clave
        else:
            false_alarms += said_clave
            data_n += 1
            data_ok += phrase_names[int(np.argmax(scores))] == p["stroke"]
    today = dt.date.today().isoformat()
    slug = re.sub(r"[^a-z0-9]+", "-", device.lower()).strip("-") or "device"
    path = out or EVALS / f"{today}-hardware-{slug}.md"
    n = 2
    while out is None and path.exists():
        path = EVALS / f"{today}-hardware-{slug}-{n}.md"
        n += 1
    command = f"uv run --project utils/strokelab python -m strokelab.hwkit analyse --recording {recording.name} --device \"{device}\""
    lines = [
        f"# Scorecard — hardware channel test: {device}",
        "",
        f"> **Generated artifact** — produced by `{command}` on {today}. Written once, never",
        "> hand-edited; re-running writes a new dated file.",
        "",
        f"Recording `{recording.name}` · markers found · clock drift {drift_ppm:+.0f} ppm · acoustic latency after the marker {1000 * offset / SR:.1f} ms · stroke-to-noise ratio {snr:.1f} dB.",
        "",
        "## Frequency response (speaker, room and microphone together)",
        "",
        "Relative to the median of the 1–4 kHz bands, in third-octave bands.",
        "",
        f"Low corner (lowest third-octave band still within the limit): {hz(corner(bands, 3))} at −3 dB, {hz(corner(bands, 10))} at −10 dB.",
        "",
        "| Band (Hz) | " + " | ".join(f"{f:.0f}" for f, _ in bands) + " |",
        "|---|" + "---|" * len(bands),
        "| dB | " + " | ".join(f"{v:+.1f}" for _, v in bands) + " |",
        "",
        "## Stroke confusion",
        "",
        "Nearest-template classification, calibrated from the first repetition of each stroke in this recording (as the preamble will), tested on the other repetitions.",
        "",
        "| Stroke set | Accuracy | Tests | Most frequent confusions (true → heard, count) |",
        "|---|---|---|---|",
    ]
    for label, (acc, worst, total) in results.items():
        lines.append(f"| {label} | {acc:.3f} | {total} | " + ("; ".join(f"`{t}` → `{h}` {c}" for t, h, c in worst) or "none") + " |")
    clave_slots = hits + misses
    lines += [
        "",
        "## Phrase with clave timeline (reserved slots)",
        "",
        f"Phrase set `{man['phrase_set']}`. Clave hit rate {hits}/{clave_slots}; false alarms {false_alarms}/{data_n}; data stroke accuracy {data_ok}/{data_n}.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines))
    logger.info("drift %+.0f ppm, SNR %.1f dB, low corner -10 dB at %s", drift_ppm, snr, hz(corner(bands, 10)))
    for label, (acc, _, total) in results.items():
        logger.info("%s: %.3f over %d", label, acc, total)
    logger.info("clave hits %d/%d, false alarms %d/%d, data %d/%d", hits, clave_slots, false_alarms, data_n, data_ok, data_n)
    logger.info("report: %s", path)
    return path


def selftest(seed: int) -> None:
    wav, man = render(4, None, seed)
    x, _ = sf.read(str(wav), dtype="float64")
    rng = np.random.default_rng(seed)
    ch = sample_channel(rng, 25.0, hp_choices=(500.0,), codec=None)
    y = transmit(np.concatenate([np.zeros(int(0.37 * SR)), x]), ch, rng, NoiseBank(rng, 60.0))
    y = apply_codec([y], "aac48")[0]
    y = resample_poly(y, 10001, 10000)
    rec = OUT / "selftest-recording.wav"
    sf.write(str(rec), y.astype(np.float32), SR, subtype="PCM_16")
    path = analyse(rec, man, "selftest simulated", OUT / "selftest-report.md")
    text = path.read_text()
    if "markers found" not in text:
        raise RuntimeError("selftest failed")
    logger.info("selftest OK (channel %s, expected drift about +100 ppm)", ch.label())


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("render")
    r.add_argument("--reps", type=int, default=4)
    r.add_argument("--phrase-set", default=None)
    r.add_argument("--seed", type=int, default=7)
    a = sub.add_parser("analyse")
    a.add_argument("--recording", type=Path, required=True)
    a.add_argument("--manifest", type=Path, default=OUT / "bongolese-hwtest.json")
    a.add_argument("--device", required=True)
    a.add_argument("--out", type=Path)
    s = sub.add_parser("selftest")
    s.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if args.command == "render":
        render(args.reps, args.phrase_set, args.seed)
    elif args.command == "analyse":
        analyse(args.recording, args.manifest, args.device, args.out)
    else:
        selftest(args.seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
