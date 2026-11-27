"""Catalogue, load and measure the VCSL samples fetched into scratch/vcsl/.

Library module; used by strokelab.characterise, strokelab.experiment and
strokelab.hwkit. Fetch the samples first:

    uv run --project utils/strokelab python -m strokelab.fetch
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from strokelab.fetch import DEST

SR = 44100

FAMILY_OF_FOLDER = {
    "Bongos": "bongo",
    "Conga": "conga",
    "Darbuka": "darbuka",
    "Frame Drum": "frame",
    "Cajon": "cajon",
    "Shaker, Small": "shakerS",
    "Shaker, Large": "shakerL",
    "Woodblock": "woodblock",
    "Claves": "claves",
    "Slit Drum": "slit",
    "Claps": "claps",
    "Agogo Bells": "agogo",
    "Cowbells": "cowbell",
    "Cabasa": "cabasa",
    "Guiro": "guiro",
    "Tambourine 1": "tamb1",
    "Tambourine 2": "tamb2",
    "Bass Drum 1": "kick",
    "Bass Drum 2": "kick",
    "Snare Drum, Modern 1": "snare",
    "Snare Drum, Modern 2": "snare",
    "Snare Drum, Modern 3": "snare",
    "Snare Drum, Rope Tension": "snare",
    "Tom 1": "tom",
    "Tom 2": "tom",
    "Hi-Hat Cymbal": "hihat",
    "Suspended Cymbal 1": "cymbal",
    "Suspended Cymbal 2": "cymbal",
}

KIT_FAMILIES = frozenset({"kick", "snare", "tom", "hihat", "cymbal"})
GESTURE_WORDS = ("roll", "cresc", "bow", "scrape", "rub", "taps")
CHOKE_MS = 120.0
CHOKE_FADE_MS = 30.0

TIMELINE_FAMILIES = frozenset({"claves"})

_SUFFIXES = re.compile(r"(_(v|vl)\d+|_rr\d+|_(Mid|Sum|Main)|_(pp|p|mp|mf|f|ff|fff)\d*(?=_|$)|_\d+$)", re.IGNORECASE)


@dataclass(frozen=True)
class Sample:
    path: Path
    folder: str
    family: str
    stroke: str
    take: str

    @property
    def rel(self) -> str:
        return str(self.path.relative_to(DEST))


@dataclass
class StrokeClass:
    name: str
    family: str
    samples: list[Sample] = field(default_factory=list)

    @property
    def is_timeline(self) -> bool:
        return self.family in TIMELINE_FAMILIES


def stroke_name(folder: str, stem: str) -> str:
    family = FAMILY_OF_FOLDER[folder.split("/")[0]]
    legacy = "/Legacy" in folder
    core = stem
    previous = None
    while previous != core:
        previous = core
        core = _SUFFIXES.sub("", core)
    core = re.sub(r"\d+$", "", core.replace("gurio", "guiro")) if family == "guiro" and legacy else core
    core = core.replace("Mid_", "").replace(" ", "")
    name = f"{family}:{core}"
    return name + (":legacy" if legacy else "")


def catalogue() -> list[Sample]:
    samples = []
    for path in sorted(DEST.rglob("*.wav")):
        parts = path.relative_to(DEST).parts
        folder_name = parts[2]
        folder = folder_name + ("/Legacy" if "Legacy" in parts[3:-1] else "")
        stroke = stroke_name(folder, path.stem)
        samples.append(Sample(path=path, folder=folder, family=FAMILY_OF_FOLDER[folder_name], stroke=stroke, take=path.stem))
    return samples


def classes(samples: list[Sample] | None = None) -> dict[str, StrokeClass]:
    result: dict[str, StrokeClass] = {}
    for sample in samples if samples is not None else catalogue():
        result.setdefault(sample.stroke, StrokeClass(name=sample.stroke, family=sample.family)).samples.append(sample)
    return result


def read(path: Path) -> tuple[np.ndarray, int, int]:
    data, sr = sf.read(str(path), always_2d=True, dtype="float64")
    return data, sr, data.shape[1]


def envelope(x: np.ndarray, sr: int, ms: float = 2.0) -> np.ndarray:
    width = max(1, int(sr * ms / 1000))
    kernel = np.ones(width) / width
    return np.sqrt(np.convolve(x * x, kernel, mode="same"))


def find_onset(x: np.ndarray, sr: int) -> int:
    env = envelope(x, sr, 1.0)
    peak = float(env.max())
    if peak <= 0:
        return 0
    above = int(np.argmax(env > 0.1 * peak))
    start = above
    while start > 0 and env[start] > 0.02 * peak:
        start -= 1
    return start


@lru_cache(maxsize=None)
def load_mono(path: Path) -> np.ndarray:
    data, sr, _ = read(path)
    mono = data.mean(axis=1)
    if sr != SR:
        mono = resample_poly(mono, SR, sr)
    mono = mono - mono.mean()
    onset = find_onset(mono, SR)
    start = max(0, onset - int(0.002 * SR))
    clip = mono[start:]
    peak = np.abs(clip).max()
    return clip / peak if peak > 0 else clip


def load_take(spec: str) -> np.ndarray:
    path, _, choke = spec.partition("#choke=")
    x = load_mono(Path(path))
    if not choke:
        return x
    n = int(SR * float(choke) / 1000)
    fade = int(SR * CHOKE_FADE_MS / 1000)
    y = x[:n].copy()
    y[-fade:] *= np.linspace(1, 0, fade)
    return y


def choke_spec(path: Path | str, ms: float = CHOKE_MS) -> str:
    return f"{path}#choke={ms:g}"


def is_gesture(stroke: str) -> bool:
    core = stroke.split(":")[1].lower()
    return any(word in core for word in GESTURE_WORDS)


def tail_db(x: np.ndarray, sr: int, after_s: float = 0.125) -> float:
    env = envelope(x, sr, 5.0)
    peak_index = int(np.argmax(env))
    at = peak_index + int(after_s * sr)
    if at >= len(env):
        return -120.0
    return float(20 * np.log10(env[at] / env[peak_index] + 1e-9))


def band_share(x: np.ndarray, sr: int, cutoff: float) -> float:
    spectrum = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    total = spectrum.sum()
    return float(spectrum[freqs < cutoff].sum() / total) if total > 0 else 0.0


def spectral_centroid(x: np.ndarray, sr: int) -> float:
    spectrum = np.abs(np.fft.rfft(x))
    freqs = np.fft.rfftfreq(len(x), 1 / sr)
    total = spectrum.sum()
    return float((spectrum * freqs).sum() / total) if total > 0 else 0.0


def dominant_pitch(x: np.ndarray, sr: int, lo: float = 50.0, hi: float = 1200.0) -> float:
    segment = x[int(0.02 * sr) : int(0.25 * sr)]
    if len(segment) < 256:
        return 0.0
    spectrum = np.abs(np.fft.rfft(segment * np.hanning(len(segment)), n=1 << 16))
    freqs = np.fft.rfftfreq(1 << 16, 1 / sr)
    band = (freqs >= lo) & (freqs <= hi)
    return float(freqs[band][np.argmax(spectrum[band])])


def count_attacks(x: np.ndarray, sr: int, window_ms: float = 120.0) -> int:
    env = envelope(x[: int(sr * window_ms / 1000)], sr, 6.0)
    db = 20 * np.log10(env + 1e-9)
    hop = int(0.0025 * sr)
    frames = db[::hop]
    peak = float(frames.max())
    rise = frames[2:] - frames[:-2]
    count = 0
    armed = True
    for i, r in enumerate(rise):
        if armed and r > 9.0 and frames[i + 2] > peak - 15:
            count += 1
            armed = False
        elif r < -1.0:
            armed = True
    return max(count, 1)


def measure(sample: Sample) -> dict[str, float | int | str]:
    data, sr, channels = read(sample.path)
    mono_raw = data.mean(axis=1)
    peak = float(np.abs(data).max())
    rms = float(np.sqrt(np.mean(data**2)))
    clipped = int(np.sum(np.abs(data) >= 0.999))
    x = load_mono(sample.path)
    env = envelope(x, SR, 5.0)
    peak_index = int(np.argmax(env))
    threshold = env[peak_index] * 0.01
    tail = np.nonzero(env[peak_index:] > threshold)[0]
    decay = (peak_index + (int(tail[-1]) if len(tail) else 0)) / SR
    onset_raw = find_onset(mono_raw - mono_raw.mean(), sr)
    body = x[: int(0.3 * SR)]
    return {
        "file": sample.rel,
        "stroke": sample.stroke,
        "sr": sr,
        "channels": channels,
        "duration_s": round(len(data) / sr, 3),
        "lead_silence_ms": round(1000 * onset_raw / sr, 1),
        "peak_dbfs": round(20 * np.log10(peak + 1e-12), 1),
        "rms_dbfs": round(20 * np.log10(rms + 1e-12), 1),
        "clipped_samples": clipped,
        "decay40_ms": round(1000 * decay, 0),
        "centroid_hz": round(spectral_centroid(body, SR), 0),
        "below200": round(band_share(body, SR, 200), 3),
        "below300": round(band_share(body, SR, 300), 3),
        "below400": round(band_share(body, SR, 400), 3),
        "below500": round(band_share(body, SR, 500), 3),
        "tail125_db": round(tail_db(x, SR), 1),
        "pitch_hz": round(dominant_pitch(x, SR), 1),
        "attacks": count_attacks(x, SR),
    }
