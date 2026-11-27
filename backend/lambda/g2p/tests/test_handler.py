"""Contract shape, routing and error cases from specs/api/openapi/g2p.v0.yaml.

uv run --project backend/lambda/g2p pytest tests/test_handler.py
"""

from __future__ import annotations

import base64
import json
from typing import Any

import pytest

from g2p.handler import handler
from g2p.languages import LANGUAGES, UNSUPPORTED
from tests.conftest import call, convert

ERROR_CODES = {"unsupported_language", "empty_text", "too_long", "bad_request", "engine_failed"}


def assert_error(status: int, payload: Any, code: str, expected_status: int = 422) -> None:
    assert status == expected_status
    assert set(payload) == {"error", "message"}
    assert payload["error"] == code and payload["error"] in ERROR_CODES


def test_every_codebook_language_is_classified(codebook_languages: list[str]) -> None:
    assert set(codebook_languages) == set(LANGUAGES) | UNSUPPORTED
    assert not set(LANGUAGES) & UNSUPPORTED


def test_response_shape() -> None:
    out = convert("hola mundo", "spa")
    assert set(out) == {"language", "ipa", "words", "engine", "engineVersion"}
    assert out["language"] == "spa"
    assert out["ipa"] == " ".join(w["ipa"] for w in out["words"])
    assert [w["text"] for w in out["words"]] == ["hola", "mundo"]
    assert out["engine"] in {"espeak-ng", "epitran"} and out["engineVersion"]


def test_languages_list_shape() -> None:
    status, payload = call("GET", "/g2p/languages")
    assert status == 200
    ids = [item["language"] for item in payload["languages"]]
    assert ids == sorted(LANGUAGES)
    for item in payload["languages"]:
        assert {"language", "engine", "code"} <= set(item) <= {"language", "engine", "code", "note"}


@pytest.mark.parametrize("path", ["/api/g2p/languages", "/g2p/languages/", "/api/g2p/languages/"])
def test_api_prefix_and_trailing_slash(path: str) -> None:
    assert call("GET", path)[0] == 200


def test_cors_headers_and_preflight() -> None:
    response = handler({"httpMethod": "OPTIONS", "path": "/g2p"}, None)
    assert response["statusCode"] == 204 and response["body"] == ""
    assert response["headers"]["Access-Control-Allow-Origin"]
    assert "POST" in response["headers"]["Access-Control-Allow-Methods"]


def test_base64_body() -> None:
    body = base64.b64encode(json.dumps({"text": "hola", "language": "spa"}).encode()).decode()
    response = handler({"httpMethod": "POST", "path": "/g2p", "body": body, "isBase64Encoded": True}, None)
    assert response["statusCode"] == 200


def test_unknown_route_and_wrong_method() -> None:
    assert_error(*call("GET", "/nope"), "bad_request", 404)
    assert_error(*call("GET", "/g2p"), "bad_request", 405)


@pytest.mark.parametrize(
    "body,code",
    [
        (None, "bad_request"),
        ("not json", "bad_request"),
        ([1, 2], "bad_request"),
        ({"text": "hola"}, "bad_request"),
        ({"text": "hola", "language": "spa", "extra": 1}, "bad_request"),
        ({"text": 3, "language": "spa"}, "bad_request"),
        ({"text": "", "language": "spa"}, "empty_text"),
        ({"text": "!!! 42", "language": "spa"}, "empty_text"),
        ({"text": "a" * 501, "language": "spa"}, "too_long"),
        ({"text": "hello", "language": "ewe"}, "unsupported_language"),
        ({"text": "hello", "language": "und"}, "unsupported_language"),
        ({"text": "hello", "language": "xx"}, "unsupported_language"),
    ],
)
def test_rejections(body: Any, code: str) -> None:
    assert_error(*call("POST", "/g2p", body), code)


def test_max_length_is_accepted() -> None:
    assert call("POST", "/g2p", {"text": "a" * 500, "language": "spa"})[0] == 200
