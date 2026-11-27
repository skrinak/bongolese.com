"""Export the provisional 16-stroke kit and the timeline claves as web app assets.

Reads the selected set from the results.json that strokelab.experiment writes
and the fetched VCSL takes, and writes trimmed,
loudness-matched mono 16-bit WAVs plus kit.json into frontend/web/public/kit/v0/.

Dry run by default; it prints what it would write:

    uv run --project utils/strokelab python -m strokelab.export_kit
    uv run --project utils/strokelab python -m strokelab.export_kit --apply
"""

from __future__ import annotations

import argparse
import json
import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

from strokelab.fetch import DEST
from strokelab.samples import SR, classes, load_take

log = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[3]
RESULTS = REPO_ROOT / "scratch" / "strokelab" / "results.json"
OUT = REPO_ROOT / "frontend" / "web" / "public" / "kit" / "v0"

KIT_VERSION = "0.1.0"
MAX_TAKES = 4
MAX_SECONDS = 0.6
FADE_SECONDS = 0.03
LOUDNESS_WINDOW = 0.1
TARGET_RMS = 0.18
PEAK_CEILING = 0.95
TIMELINE_STROKE = "claves:Claves1_Hit"


@dataclass(frozen=True)
class KitStroke:
    stroke_id: str
    label: str
    family: str
    role: str


ORDER: tuple[KitStroke, ...] = (
    KitStroke("snare:Snare2_HitSN", "Snare", "drum kit", "boundaries and controls"),
    KitStroke("snare:Snare4_rimshot", "Rimshot", "drum kit", "plosives"),
    KitStroke("tom:TomL_rimS", "Tom rim", "drum kit", "nasals"),
    KitStroke("cajon:Cajon_hit1", "Cajón", "percussion", "trills, taps and flaps"),
    KitStroke("hihat:HiHat_HitLoose:choked", "Hi-hat", "drum kit", "fricatives, front"),
    KitStroke("shakerS:ShakerLowFaster_Down", "Small shaker", "percussion", "fricatives, back"),
    KitStroke("shakerL:LShaker_Shake1D", "Large shaker", "percussion", "approximants and laterals"),
    KitStroke("cabasa:Cabasa1_Rub", "Cabasa", "percussion", "clicks, implosives, ejectives"),
    KitStroke("cymbal:susCymb1_hit_stick:choked", "Cymbal", "drum kit", "other consonant symbols"),
    KitStroke("cymbal:susCymb1_hit_bell:choked", "Cymbal bell", "drum kit", "close vowels"),
    KitStroke("agogo:Agogo_High", "Agogo high", "bells", "close-mid vowels"),
    KitStroke("agogo:Agogo_Low", "Agogo low", "bells", "open-mid vowels"),
    KitStroke("agogo:agogoBell3:legacy", "Agogo deep", "bells", "open vowels"),
    KitStroke("cowbell:Cowbell2_Double", "Cowbell", "bells", "diacritics"),
    KitStroke("cowbell:Cowbell2_Muted", "Cowbell muted", "bells", "diacritics"),
    KitStroke("woodblock:wood_click", "Woodblock", "percussion", "stress, length and tone"),
)


def prepare(spec: str) -> np.ndarray:
    x = load_take(spec)[: int(MAX_SECONDS * SR)].astype(np.float64)
    fade = int(FADE_SECONDS * SR)
    if len(x) > fade:
        x[-fade:] *= np.linspace(1.0, 0.0, fade)
    head = x[: int(LOUDNESS_WINDOW * SR)]
    rms = float(np.sqrt(np.mean(head * head))) if len(head) else 0.0
    gain = TARGET_RMS / rms if rms > 0 else 1.0
    peak = float(np.abs(x).max()) * gain
    if peak > PEAK_CEILING:
        gain *= PEAK_CEILING / peak
    return x * gain


def source_rel(spec: str) -> str:
    path, _, choke = spec.partition("#")
    rel = str(Path(path).relative_to(DEST))
    return f"{rel}#{choke}" if choke else rel


def plan() -> tuple[dict[str, object], dict[str, np.ndarray]]:
    results = json.loads(RESULTS.read_text())
    members = set(results["final_sets"]["16"]["members"])
    chosen = {s.stroke_id for s in ORDER}
    if members != chosen:
        raise SystemExit(f"results.json 16-set differs from ORDER: {sorted(members ^ chosen)}")
    info = results["candidate_info"]
    audio: dict[str, np.ndarray] = {}
    strokes = []
    for index, stroke in enumerate(ORDER):
        specs = sorted(info[stroke.stroke_id]["specs"])[:MAX_TAKES]
        files = []
        for take, spec in enumerate(specs):
            name = f"s{index:02d}_t{take}.wav"
            audio[name] = prepare(spec)
            files.append({"file": name, "source": source_rel(spec)})
        strokes.append(
            {
                "index": index,
                "id": stroke.stroke_id,
                "label": stroke.label,
                "family": stroke.family,
                "role": stroke.role,
                "choked": stroke.stroke_id.endswith(":choked"),
                "takes": files,
            }
        )
    clave_samples = sorted(classes()[TIMELINE_STROKE].samples, key=lambda s: s.take)[:MAX_TAKES]
    clave_files = []
    for take, sample in enumerate(clave_samples):
        name = f"clave_t{take}.wav"
        audio[name] = prepare(str(sample.path))
        clave_files.append({"file": name, "source": source_rel(str(sample.path))})
    manifest: dict[str, object] = {
        "version": KIT_VERSION,
        "sampleRate": SR,
        "source": "Versilian Community Sample Library (VCSL), CC0, https://github.com/sgossner/VCSL",
        "selection": "decisions/evals/2026-11-27-stroke-separability-kit.md, unconstrained 16-stroke set",
        "strokes": strokes,
        "timeline": {"id": TIMELINE_STROKE, "label": "Claves", "takes": clave_files},
    }
    return manifest, audio


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write the files (default is a dry run)")
    args = parser.parse_args()
    manifest, audio = plan()
    total = sum(len(x) for x in audio.values()) * 2
    log.info("%d files, %.1f MB, into %s", len(audio) + 1, total / 1e6, OUT.relative_to(REPO_ROOT))
    for name, x in audio.items():
        log.info("  %s  %.0f ms", name, 1000 * len(x) / SR)
    if not args.apply:
        log.info("dry run; pass --apply to write")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for stale in OUT.glob("*.wav"):
        stale.unlink()
    for name, x in audio.items():
        sf.write(str(OUT / name), x.astype(np.float32), SR, subtype="PCM_16")
    (OUT / "kit.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    log.info("written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
