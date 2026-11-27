"""Download the hand-percussion folders of VCSL into scratch/vcsl/.

Run from the repository root:

    uv run --project utils/strokelab python -m strokelab.fetch

Only WAV files inside the folders listed in FOLDERS are fetched. Every path is
checked to stay inside the destination, and every file must start with a RIFF
WAVE header or it is discarded. Existing files are skipped, so re-running only
fetches what is missing.
"""

from __future__ import annotations

import json
import logging
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

logger = logging.getLogger(__name__)

REPO = "sgossner/VCSL"
BRANCH = "master"
REPO_ROOT = Path(__file__).resolve().parents[3]
DEST = REPO_ROOT / "scratch" / "vcsl"

FOLDERS: tuple[str, ...] = (
    "Membranophones/Struck Membranophones/Bongos",
    "Membranophones/Struck Membranophones/Conga",
    "Membranophones/Struck Membranophones/Darbuka",
    "Membranophones/Struck Membranophones/Frame Drum",
    "Idiophones/Struck Idiophones/Cajon",
    "Idiophones/Struck Idiophones/Shaker, Small",
    "Idiophones/Struck Idiophones/Shaker, Large",
    "Idiophones/Struck Idiophones/Woodblock",
    "Idiophones/Struck Idiophones/Claves",
    "Idiophones/Struck Idiophones/Slit Drum",
    "Idiophones/Struck Idiophones/Claps",
    "Idiophones/Struck Idiophones/Agogo Bells",
    "Idiophones/Struck Idiophones/Cowbells",
    "Idiophones/Struck Idiophones/Cabasa",
    "Idiophones/Struck Idiophones/Guiro",
    "Idiophones/Struck Idiophones/Tambourine 1",
    "Idiophones/Struck Idiophones/Tambourine 2",
    "Membranophones/Struck Membranophones/Bass Drum 1",
    "Membranophones/Struck Membranophones/Bass Drum 2",
    "Membranophones/Struck Membranophones/Snare Drum, Modern 1",
    "Membranophones/Struck Membranophones/Snare Drum, Modern 2",
    "Membranophones/Struck Membranophones/Snare Drum, Modern 3",
    "Membranophones/Struck Membranophones/Snare Drum, Rope Tension",
    "Membranophones/Struck Membranophones/Tom 1",
    "Membranophones/Struck Membranophones/Tom 2",
    "Idiophones/Struck Idiophones/Hi-Hat Cymbal",
    "Idiophones/Struck Idiophones/Suspended Cymbal 1",
    "Idiophones/Struck Idiophones/Suspended Cymbal 2",
)


def list_wavs() -> list[str]:
    url = f"https://api.github.com/repos/{REPO}/git/trees/{BRANCH}?recursive=1"
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "strokelab"})
    with urllib.request.urlopen(request, timeout=60) as response:
        tree = json.load(response)
    if tree.get("truncated"):
        raise RuntimeError("GitHub returned a truncated tree")
    paths = []
    for entry in tree["tree"]:
        path = entry["path"]
        if entry["type"] != "blob" or not path.lower().endswith(".wav"):
            continue
        if any(path.startswith(folder + "/") for folder in FOLDERS):
            paths.append(path)
    return sorted(paths)


def safe_target(path: str) -> Path:
    target = (DEST / path).resolve()
    if DEST.resolve() not in target.parents:
        raise ValueError(f"path escapes destination: {path!r}")
    return target


def fetch_one(path: str) -> str:
    target = safe_target(path)
    if target.exists() and target.stat().st_size > 44:
        return "skipped"
    url = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/" + urllib.parse.quote(path)
    request = urllib.request.Request(url, headers={"User-Agent": "strokelab"})
    with urllib.request.urlopen(request, timeout=120) as response:
        data = response.read()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        logger.warning("discarded non-WAV payload: %s", path)
        return "rejected"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return "fetched"


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    paths = list_wavs()
    logger.info("%d WAV files in %d folders", len(paths), len(FOLDERS))
    counts: dict[str, int] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for outcome in pool.map(fetch_one, paths):
            counts[outcome] = counts.get(outcome, 0) + 1
    logger.info("done: %s -> %s", counts, DEST)
    return 0 if counts.get("rejected", 0) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
