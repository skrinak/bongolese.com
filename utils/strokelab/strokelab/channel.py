"""Simulate the speaker-to-microphone channel a Bongolese phrase travels through.

Library module; used by strokelab.experiment. The chain is: mixed source ->
phone-speaker model (resonant high-pass, low-pass, soft clipping) -> synthetic
room impulse response -> additive pink or babble noise at a set SNR ->
microphone high-pass -> random gain and 16-bit quantisation -> optional lossy
codec round trip through ffmpeg (Opus or AAC). apply_codec() batches many
renders into one ffmpeg call and realigns them by cross-correlation.
"""

from __future__ import annotations

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt, sosfilt_zi

from strokelab.samples import SR

CODECS = {
    "opus16": ["-c:a", "libopus", "-b:a", "16k"],
    "opus24": ["-c:a", "libopus", "-b:a", "24k"],
    "aac32": ["-c:a", "aac", "-b:a", "32k"],
    "aac48": ["-c:a", "aac", "-b:a", "48k"],
}
CODEC_SUFFIX = {"opus16": ".ogg", "opus24": ".ogg", "aac32": ".m4a", "aac48": ".m4a"}


@dataclass(frozen=True)
class Channel:
    hp_hz: float
    hp_q: float
    lp_hz: float
    drive: float
    rt60: float
    drr_db: float
    snr_db: float | None
    noise: str
    mic_hp_hz: float
    gain_db: float
    codec: str | None
    rir_seed: int = 0

    @property
    def is_digital(self) -> bool:
        return self.hp_hz <= 0

    def label(self) -> str:
        if self.is_digital:
            return "digital"
        snr = "inf" if self.snr_db is None else f"{self.snr_db:.0f}"
        return f"hp{self.hp_hz:.0f}/rt{self.rt60:.2f}/snr{snr}/{self.noise}/{self.codec or 'pcm'}"


DIGITAL = Channel(0, 0.7, 0, 1.0, 0, 99, None, "none", 0, 0, None)


def sample_channel(
    rng: np.random.Generator,
    snr_db: float | None,
    codec_share: float = 0.3,
    hp_choices: tuple[float, ...] = (300.0, 500.0, 800.0),
    codec: str | None = "random",
) -> Channel:
    chosen_codec = codec
    if codec == "random":
        chosen_codec = str(rng.choice(list(CODECS))) if rng.random() < codec_share else None
    return Channel(
        hp_hz=float(rng.choice(hp_choices)) * float(rng.uniform(0.9, 1.1)),
        hp_q=float(rng.uniform(0.7, 1.4)),
        lp_hz=float(rng.uniform(8000, 12000)),
        drive=float(rng.uniform(1.0, 3.0)),
        rt60=float(rng.uniform(0.2, 0.8)),
        drr_db=float(rng.uniform(0.0, 12.0)),
        snr_db=snr_db,
        noise=str(rng.choice(["pink", "babble"])),
        mic_hp_hz=float(rng.uniform(80, 150)),
        gain_db=float(rng.uniform(-12, 6)),
        codec=chosen_codec,
        rir_seed=int(rng.integers(1, 1 << 30)),
    )


def biquad_highpass(fc: float, q: float) -> np.ndarray:
    w0 = 2 * np.pi * fc / SR
    alpha = np.sin(w0) / (2 * q)
    cos = np.cos(w0)
    b = np.array([(1 + cos) / 2, -(1 + cos), (1 + cos) / 2])
    a = np.array([1 + alpha, -2 * cos, 1 - alpha])
    return np.concatenate([b / a[0], a / a[0]])[None, :]


def _filter(sos: np.ndarray, x: np.ndarray) -> np.ndarray:
    return sosfilt(sos, x, zi=sosfilt_zi(sos) * 0.0)[0]


def speaker(x: np.ndarray, ch: Channel) -> np.ndarray:
    y = _filter(biquad_highpass(ch.hp_hz, ch.hp_q), x)
    y = _filter(biquad_highpass(ch.hp_hz * 0.7, 0.6), y)
    y = _filter(butter(4, ch.lp_hz, "low", fs=SR, output="sos"), y)
    peak = np.abs(y).max()
    if peak > 0:
        y = np.tanh(ch.drive * y / peak) / np.tanh(ch.drive) * peak
    return y


def room_ir(ch: Channel, rng: np.random.Generator) -> np.ndarray:
    rng = np.random.default_rng(ch.rir_seed) if ch.rir_seed else rng
    n = int(SR * min(1.2 * ch.rt60, 1.0))
    t = np.arange(n) / SR
    low = _filter(butter(2, 2000, "low", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-6.91 * t / ch.rt60)
    high = _filter(butter(2, 2000, "high", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-6.91 * t / (0.6 * ch.rt60))
    reverberant = low + high
    reverberant[: int(0.004 * SR)] = 0
    for delay_ms, gain in ((3, 0.6), (7, 0.45), (13, 0.35), (19, 0.3)):
        idx = int(delay_ms * (1 + 0.3 * rng.random()) * SR / 1000)
        reverberant[idx] += gain * float(rng.choice([-1, 1])) * np.sqrt(np.sum(reverberant**2) / 4)
    reverberant *= np.sqrt(10 ** (-ch.drr_db / 10) / np.sum(reverberant**2))
    reverberant[0] += 1.0
    return reverberant


def pink(n: int, rng: np.random.Generator) -> np.ndarray:
    spectrum = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spectrum[1:] /= np.sqrt(freqs[1:])
    spectrum[0] = 0
    y = np.fft.irfft(spectrum, n)
    return y / y.std()


def babble(n: int, rng: np.random.Generator, talkers: int = 6) -> np.ndarray:
    total = np.zeros(n)
    t = np.arange(n) / SR
    for _ in range(talkers):
        voice = rng.standard_normal(n)
        for centre in rng.uniform([300, 900, 2200], [800, 1800, 3200]):
            band = butter(2, [centre * 0.8, centre * 1.25], "band", fs=SR, output="sos")
            total_band = _filter(band, voice)
            rate = rng.uniform(3, 6)
            envelope = np.clip(np.sin(2 * np.pi * rate * t + rng.uniform(0, 2 * np.pi)), 0, None) ** 2
            total += total_band * envelope
    return total / total.std()


class NoiseBank:
    def __init__(self, rng: np.random.Generator, seconds: float = 30.0) -> None:
        n = int(SR * seconds)
        self.banks = {"pink": pink(n, rng), "babble": babble(n, rng)}

    def take(self, kind: str, n: int, rng: np.random.Generator) -> np.ndarray:
        bank = self.banks[kind]
        if n >= len(bank):
            bank = np.tile(bank, n // len(bank) + 2)
        start = int(rng.integers(0, len(bank) - n))
        return bank[start : start + n]


def transmit(x: np.ndarray, ch: Channel, rng: np.random.Generator, noise: NoiseBank) -> np.ndarray:
    if ch.is_digital:
        return x.copy()
    y = speaker(x, ch)
    y = fftconvolve(y, room_ir(ch, rng))[: len(x)]
    if ch.snr_db is not None:
        active = y[np.abs(y) > 0.01 * np.abs(y).max()]
        power = float(np.mean(active**2)) if len(active) else float(np.mean(y**2))
        y = y + noise.take(ch.noise, len(y), rng) * np.sqrt(power / 10 ** (ch.snr_db / 10))
    y = _filter(butter(2, ch.mic_hp_hz, "high", fs=SR, output="sos"), y)
    peak = np.abs(y).max()
    y = y / peak * 0.5 * 10 ** (ch.gain_db / 20) if peak > 0 else y
    return np.round(np.clip(y, -1, 1) * 32767) / 32767


def apply_codec(signals: list[np.ndarray], codec: str) -> list[np.ndarray]:
    gap = np.zeros(int(0.3 * SR))
    pieces = [gap]
    offsets = []
    cursor = len(gap)
    for s in signals:
        offsets.append(cursor)
        pieces += [s, gap]
        cursor += len(s) + len(gap)
    joined = np.concatenate(pieces)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.wav"
        enc = Path(tmp) / ("enc" + CODEC_SUFFIX[codec])
        dec = Path(tmp) / "out.wav"
        sf.write(str(src), joined.astype(np.float32), SR, subtype="PCM_16")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", *CODECS[codec], str(enc)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(enc), "-ac", "1", "-ar", str(SR), str(dec)], check=True)
        decoded, _ = sf.read(str(dec), dtype="float64")
    if decoded.ndim > 1:
        decoded = decoded.mean(axis=1)
    probe = min(len(joined), int(SR * 3))
    corr = fftconvolve(decoded[: probe + 4096], joined[:probe][::-1], mode="full")
    lag = int(np.argmax(np.abs(corr))) - (probe - 1)
    decoded = np.pad(decoded, (max(0, -lag), len(joined)))[max(0, lag) : max(0, lag) + len(joined)]
    return [decoded[o : o + len(s)] for o, s in zip(offsets, signals, strict=True)]
