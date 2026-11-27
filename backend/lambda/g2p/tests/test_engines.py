"""Engine behaviour per language, through the handler.

uv run --project backend/lambda/g2p pytest tests/test_engines.py
"""

from __future__ import annotations

import pytest

from g2p.text import non_ipa_chars
from tests.conftest import call, convert, needs_espeak


@needs_espeak
def test_espeak_english() -> None:
    out = convert("Hello, world!", "eng")
    assert out["engine"] == "espeak-ng"
    assert out["ipa"] == "həlˈoʊ wˈɜːld"


@needs_espeak
def test_espeak_strips_language_switch_markers() -> None:
    out = convert("le weekend", "fra")
    assert "(" not in out["ipa"] and ")" not in out["ipa"]
    assert "wiːkˈɛnd" in out["ipa"]


@needs_espeak
def test_espeak_mandarin_has_no_tone_digits_or_markers() -> None:
    out = convert("吃日是学生", "cmn")
    assert not any(ch.isdigit() or ch in ".-ɜh" for ch in out["ipa"])
    assert "ʈʂʰ" in out["ipa"] and "ʐ" in out["ipa"] and "ʂ" in out["ipa"]


@needs_espeak
@pytest.mark.parametrize(
    "language,text", [("rus", "Привет мир"), ("arb", "مرحبا"), ("hin", "नमस्ते"), ("por", "coração")]
)
def test_espeak_languages_give_pure_ipa(language: str, text: str) -> None:
    out = convert(text, language)
    assert out["ipa"] and non_ipa_chars(out["ipa"]) == []


def test_epitran_yoruba_keeps_tone_marks() -> None:
    out = convert("Ọmọ àárọ̀", "yor")
    assert out["engine"] == "epitran"
    assert out["ipa"] == "ɔmɔ àárɔ̀"


def test_epitran_zulu_clicks() -> None:
    assert "ǃ" in convert("iqanda", "zul")["ipa"]


def test_epitran_swahili_typographic_apostrophe() -> None:
    assert convert("Ng’ombe", "swh")["ipa"] == "ŋombe"


def test_epitran_turkish_dotted_and_dotless_capitals() -> None:
    assert convert("İstanbul Işık", "tur")["ipa"] == "istanbul ɯʃɯk"


def test_epitran_japanese_katakana_read_as_hiragana() -> None:
    assert non_ipa_chars(convert("ラーメン", "jpn")["ipa"]) == []


def test_epitran_japanese_kanji_rejected() -> None:
    status, payload = call("POST", "/g2p", {"text": "日本語", "language": "jpn"})
    assert status == 422 and payload["error"] == "engine_failed"


def test_spanish_normalises_g() -> None:
    assert convert("guerra", "spa")["ipa"] == "ɡera"
