"""Run eSpeak NG (subprocess) and Epitran (in-process) on a list of words.

Library module; see g2p.handler. eSpeak NG must be on PATH, or set ESPEAK_NG_BIN. The eSpeak
invocation follows utils/g2p_bakeoff/bakeoff.py: one word per stdin line with `-q --ipa`, falling
back to one call per word when the line count does not match.
"""

from __future__ import annotations

import logging
import os
import re
import subprocess
from functools import cache
from importlib.metadata import version
from typing import Any

from g2p.errors import G2pError
from g2p.languages import LanguageEngine
from g2p.text import clean_ipa, fold_apostrophes

logger = logging.getLogger(__name__)

ESPEAK_TIMEOUT_S = 10.0
LANGUAGE_SWITCH = re.compile(r"\([A-Za-z0-9-]+\)")
MANDARIN_REWRITES = (("ts.h", "ʈʂʰ"), ("ts.", "ʈʂ"), ("s.", "ʂ"), ("i.", "ɻ̩"), ("o-", "ɤ"))
MANDARIN_TONE_MARKS = str.maketrans("", "", "12345ɜ")
KANJI = re.compile(r"[㐀-䶿一-鿿豈-﫿]")
KATAKANA_START, KATAKANA_END, KANA_OFFSET = 0x30A1, 0x30F6, 0x60


def espeak_bin() -> str:
    return os.environ.get("ESPEAK_NG_BIN", "espeak-ng")


def _run_espeak(args: list[str], stdin: str | None) -> str:
    try:
        result = subprocess.run(
            [espeak_bin(), *args],
            input=stdin,
            capture_output=True,
            text=True,
            check=True,
            timeout=ESPEAK_TIMEOUT_S,
        )
    except FileNotFoundError as exc:
        raise G2pError("engine_failed", "eSpeak NG is not installed on this server") from exc
    except subprocess.TimeoutExpired as exc:
        raise G2pError("engine_failed", "eSpeak NG timed out") from exc
    except subprocess.CalledProcessError as exc:
        logger.warning("espeak-ng failed: %s", exc.stderr)
        raise G2pError("engine_failed", "eSpeak NG failed on this text") from exc
    return result.stdout


@cache
def espeak_version() -> str:
    out = _run_espeak(["--version"], None)
    match = re.search(r"(\d+\.\d+(?:\.\d+)?)", out)
    return match.group(1) if match else out.strip()


def epitran_version() -> str:
    return version("epitran")


def engine_version(engine: str) -> str:
    return espeak_version() if engine == "espeak-ng" else epitran_version()


def _mandarin(raw: str) -> str:
    out = raw
    for old, new in MANDARIN_REWRITES:
        out = out.replace(old, new)
    out = out.translate(MANDARIN_TONE_MARKS)
    return out.replace("h", "ʰ")


def espeak_words(entry: LanguageEngine, words: list[str]) -> list[str]:
    args = ["-q", "--ipa", "-v", entry.code]
    lines = [line.strip() for line in _run_espeak(args, "\n".join(words) + "\n").splitlines()]
    if len(lines) != len(words):
        lines = [_run_espeak([*args, word], None).strip() for word in words]
    results = []
    for raw in lines:
        unmarked = LANGUAGE_SWITCH.sub("", raw)
        if entry.language == "cmn":
            unmarked = _mandarin(unmarked)
        results.append(clean_ipa(unmarked))
    return results


@cache
def _epitran(code: str) -> Any:
    import epitran

    return epitran.Epitran(code)


def _prepare_epitran(language: str, word: str) -> str:
    folded = fold_apostrophes(word)
    if language == "tur":
        folded = folded.replace("İ", "i").replace("I", "ı")
    if language == "jpn":
        if KANJI.search(folded):
            raise G2pError("engine_failed", f"Japanese kanji are not supported yet; write '{word}' in kana")
        folded = "".join(
            chr(ord(ch) - KANA_OFFSET) if KATAKANA_START <= ord(ch) <= KATAKANA_END else ch for ch in folded
        )
    return folded.lower()


def epitran_words(entry: LanguageEngine, words: list[str]) -> list[str]:
    try:
        epi = _epitran(entry.code)
    except Exception as exc:
        logger.exception("epitran failed to load %s", entry.code)
        raise G2pError("engine_failed", f"Epitran could not load {entry.code}") from exc
    results = []
    for word in words:
        prepared = _prepare_epitran(entry.language, word)
        try:
            raw = str(epi.transliterate(prepared))
        except Exception as exc:
            logger.exception("epitran failed on a word")
            raise G2pError("engine_failed", f"Epitran failed on '{word}'") from exc
        results.append(clean_ipa(raw))
    return results


def convert(entry: LanguageEngine, words: list[str]) -> list[str]:
    if entry.engine == "espeak-ng":
        return espeak_words(entry, words)
    return epitran_words(entry, words)
