"""Which engine converts which codebook language, chosen from the M0 bake-off.

Library module; see g2p.handler. Language ids are the `language` values in
specs/timelines/codebook.v0.json. Evidence: decisions/evals/2026-11-27-g2p-bakeoff.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Engine = Literal["espeak-ng", "epitran"]


@dataclass(frozen=True)
class LanguageEngine:
    language: str
    engine: Engine
    code: str
    note: str | None = None


LANGUAGES: dict[str, LanguageEngine] = {
    entry.language: entry
    for entry in (
        LanguageEngine("eng", "espeak-ng", "en-us", "Best measured engine for US English in M0 (15.7% phone error)."),
        LanguageEngine("spa", "epitran", "spa-Latn", "Best measured engine for Spanish in M0 (4.7% phone error)."),
        LanguageEngine(
            "fra",
            "espeak-ng",
            "fr-fr",
            "CharsiuG2P measured better (3.4%) but is not deployed; eSpeak NG measured 5.8%.",
        ),
        LanguageEngine(
            "por",
            "espeak-ng",
            "pt-br",
            "Not measured in M0. eSpeak NG places stress and vowel reduction, which Epitran's rules lack; "
            "Brazilian voice.",
        ),
        LanguageEngine(
            "arb",
            "espeak-ng",
            "ar",
            "Best measured engine for Arabic in M0 (16.8%). Unvocalised text: short vowels are guessed.",
        ),
        LanguageEngine("tur", "epitran", "tur-Latn", "Not measured in M0; regular spelling."),
        LanguageEngine("yor", "epitran", "yor-Latn", "Only engine with Yorùbá in M0 (13.6%). Tone marks are kept."),
        LanguageEngine(
            "hin",
            "espeak-ng",
            "hi",
            "CharsiuG2P measured better (18.0%) but is not deployed; eSpeak NG measured 30.8%.",
        ),
        LanguageEngine("rus", "espeak-ng", "ru", "Not measured in M0. eSpeak NG places stress, which Epitran cannot."),
        LanguageEngine(
            "swh", "epitran", "swa-Latn", "Best measured engine for Swahili in M0 (36.0%, inflated by notation)."
        ),
        LanguageEngine("zul", "epitran", "zul-Latn", "Only engine with Zulu in M0 (8.6%)."),
        LanguageEngine("amh", "epitran", "amh-Ethi", "Not measured in M0; Ge'ez script is a regular syllabary."),
        LanguageEngine("hau", "epitran", "hau-Latn", "Not measured in M0; eSpeak NG has no Hausa voice."),
        LanguageEngine(
            "cmn",
            "espeak-ng",
            "cmn",
            "Tones are dropped: eSpeak NG marks only a tone's starting pitch, which is ambiguous between tones. "
            "CharsiuG2P measured better (21.4%) but is not deployed.",
        ),
        LanguageEngine(
            "jpn",
            "epitran",
            "jpn-Hira",
            "Kana only: katakana is read as hiragana, and text with kanji is rejected. Best measured in M0 (7.2%).",
        ),
    )
}

UNSUPPORTED: frozenset[str] = frozenset({"ewe", "lin", "fon", "twi", "kon", "und"})
