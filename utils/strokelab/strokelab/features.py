"""Log-mel onset features for stroke classification.

Library module; used by strokelab.experiment and strokelab.hwkit. A window of
window_ms starting 5 ms before the onset is turned into a 40-band log-mel
patch (512-point FFT, 128-sample hop at 44.1 kHz), normalised so its loudest
cell is 0 dB and floored at -80 dB, then flattened. The normalisation makes
the feature independent of playback and capture gain.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from strokelab.samples import SR

N_FFT = 512
HOP = 128
N_MELS = 40
F_MIN = 40.0
F_MAX = 16000.0
PRE_MS = 5.0


def _hz_to_mel(f: np.ndarray | float) -> np.ndarray:
    return 2595.0 * np.log10(1.0 + np.asarray(f) / 700.0)


def _mel_to_hz(m: np.ndarray) -> np.ndarray:
    return 700.0 * (10 ** (m / 2595.0) - 1.0)


@lru_cache(maxsize=1)
def mel_filterbank() -> np.ndarray:
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    edges = _mel_to_hz(np.linspace(_hz_to_mel(F_MIN), _hz_to_mel(F_MAX), N_MELS + 2))
    bank = np.zeros((N_MELS, len(freqs)))
    for i in range(N_MELS):
        lo, mid, hi = edges[i], edges[i + 1], edges[i + 2]
        rising = (freqs - lo) / (mid - lo)
        falling = (hi - freqs) / (hi - mid)
        bank[i] = np.clip(np.minimum(rising, falling), 0, None)
    return bank


@lru_cache(maxsize=1)
def _window() -> np.ndarray:
    return np.hanning(N_FFT)


def n_frames(window_ms: float) -> int:
    span = int(SR * (window_ms + PRE_MS) / 1000)
    return 1 + max(0, (span - N_FFT) // HOP)


def logmel(x: np.ndarray, onset: int, window_ms: float) -> np.ndarray:
    start = onset - int(SR * PRE_MS / 1000)
    span = int(SR * (window_ms + PRE_MS) / 1000)
    padded = np.zeros(span + N_FFT)
    lo = max(0, start)
    hi = min(len(x), start + span + N_FFT)
    padded[lo - start : hi - start] = x[lo:hi]
    frames = n_frames(window_ms)
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(frames)[:, None]
    spectra = np.abs(np.fft.rfft(padded[idx] * _window(), axis=1)) ** 2
    mel = spectra @ mel_filterbank().T
    db = 10 * np.log10(mel + 1e-12)
    db -= db.max()
    return np.maximum(db, -80.0).ravel().astype(np.float32)
