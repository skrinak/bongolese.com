"""Tokenisation and IPA clean-up rules.

uv run --project backend/lambda/g2p pytest tests/test_text.py
"""

from __future__ import annotations

import unicodedata

from g2p.text import clean_ipa, non_ipa_chars, split_words


def test_split_drops_punctuation_and_digits() -> None:
    assert split_words("Hello, world! 42 times.") == ["Hello", "world", "times"]


def test_split_keeps_inner_apostrophes_and_hyphens() -> None:
    assert split_words("ng'ombe don't well-known 'quoted'") == ["ng'ombe", "don't", "well-known", "quoted"]


def test_split_treats_joined_punctuation_as_a_break() -> None:
    assert split_words("end.Start") == ["end", "Start"]


def test_split_keeps_combining_marks() -> None:
    assert split_words("नमस्ते। दुनिया") == ["नमस्ते", "दुनिया"]


def test_clean_maps_g_and_keeps_stress_length_and_tone() -> None:
    assert clean_ipa("ˈɡaːg˥˩") == "ˈɡaːɡ˥˩"


def test_clean_drops_digits_punctuation_and_linking_marks() -> None:
    assert clean_ipa("lə- ʃa.t‿a 2") == "lə ʃata"


def test_clean_drops_pieces_with_only_marks() -> None:
    assert clean_ipa("ˈ həˈloʊ") == "həˈloʊ"


def test_clean_output_is_nfc() -> None:
    out = clean_ipa("ɔ̀")
    assert out == unicodedata.normalize("NFC", out)


def test_non_ipa_chars_flags_other_scripts() -> None:
    assert non_ipa_chars("ラːメン") == ["メ", "ラ", "ン"]
    assert non_ipa_chars("ǃʰuɓona βθχ") == []
