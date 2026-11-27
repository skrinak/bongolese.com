"""Split input text into words and turn engine output into contract-clean IPA.

Library module; see g2p.handler. The rules implement the `ipa` field of
specs/api/openapi/g2p.v0.yaml: standard IPA code points only, no engine markers, punctuation or
digits, stress and length kept, `g` written as `ɡ`, NFC.
"""

from __future__ import annotations

import unicodedata

WORD_JOINERS = frozenset({"'", "’", "ʼ", "-", "‐"})
APOSTROPHE_FOLD = {"’": "'"}
IPA_LETTER_MAP = {"g": "ɡ", "ᵻ": "ɨ", "ᵿ": "ʉ"}
GREEK_IPA = frozenset({"β", "θ", "χ"})
MODIFIER_BLOCK = range(0x02B0, 0x0300)
PHONETIC_EXTENSIONS = range(0x1D00, 0x1DC0)


def _keeps_in_input(ch: str) -> bool:
    return unicodedata.category(ch)[0] in "LM" or ch in WORD_JOINERS


def split_words(text: str) -> list[str]:
    normalised = unicodedata.normalize("NFC", text)
    spaced = "".join(ch if _keeps_in_input(ch) else " " for ch in normalised)
    words = []
    for token in spaced.split():
        word = token.strip("".join(WORD_JOINERS))
        if any(unicodedata.category(ch).startswith("L") for ch in word):
            words.append(word)
    return words


def fold_apostrophes(word: str) -> str:
    return "".join(APOSTROPHE_FOLD.get(ch, ch) for ch in word)


def _is_kept_symbol(ch: str) -> bool:
    return ord(ch) in MODIFIER_BLOCK


def _drop(ch: str) -> bool:
    category = unicodedata.category(ch)
    if category[0] in "PNZC":
        return True
    return category[0] == "S" and not _is_kept_symbol(ch)


def is_ipa_char(ch: str) -> bool:
    category = unicodedata.category(ch)
    if category[0] == "M" or ord(ch) in MODIFIER_BLOCK or ord(ch) in PHONETIC_EXTENSIONS:
        return True
    if category[0] != "L":
        return False
    return ch in GREEK_IPA or "LATIN" in unicodedata.name(ch, "")


def clean_piece(raw: str) -> str:
    decomposed = unicodedata.normalize("NFD", raw)
    kept = []
    for ch in decomposed:
        if _drop(ch):
            continue
        mapped = IPA_LETTER_MAP.get(ch, ch)
        kept.append(mapped.lower() if unicodedata.category(mapped) == "Lu" else mapped)
    result = unicodedata.normalize("NFC", "".join(kept))
    if not any(unicodedata.category(ch).startswith("L") and not _is_kept_symbol(ch) for ch in result):
        return ""
    return result


def clean_ipa(raw: str) -> str:
    pieces = (clean_piece(piece) for piece in raw.split())
    return " ".join(piece for piece in pieces if piece)


def non_ipa_chars(ipa: str) -> list[str]:
    return sorted({ch for ch in ipa if ch != " " and not is_ipa_char(ch)})
