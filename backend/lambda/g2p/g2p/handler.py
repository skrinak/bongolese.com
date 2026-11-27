"""AWS Lambda handler for the text-to-IPA service: specs/api/openapi/g2p.v0.yaml.

Routes, behind an API Gateway REST proxy integration (an `/api` prefix is tolerated):

    POST /g2p             {"text": "...", "language": "eng"} -> G2pResponse
    GET  /g2p/languages   -> LanguageList
    OPTIONS <any>         -> 204 CORS preflight

Every rejected POST returns 422 with an `Error` body. Run one request locally with g2p.local.
"""

from __future__ import annotations

import base64
import json
import logging
import os
from collections.abc import Mapping
from typing import Any

from g2p.engines import convert, engine_version
from g2p.errors import G2pError
from g2p.languages import LANGUAGES, UNSUPPORTED
from g2p.text import non_ipa_chars, split_words

logger = logging.getLogger(__name__)

MAX_TEXT = 500
REQUEST_KEYS = frozenset({"text", "language"})
ROUTES = {"/g2p": "POST", "/g2p/languages": "GET"}


def cors_headers() -> dict[str, str]:
    return {
        "Access-Control-Allow-Origin": os.environ.get("G2P_ALLOWED_ORIGIN", "*"),
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Content-Type": "application/json; charset=utf-8",
    }


def respond(status: int, payload: Mapping[str, Any] | None) -> dict[str, Any]:
    return {
        "statusCode": status,
        "headers": cors_headers(),
        "body": "" if payload is None else json.dumps(payload, ensure_ascii=False),
    }


def error_response(status: int, error: G2pError) -> dict[str, Any]:
    return respond(status, {"error": error.code, "message": error.message})


def _method(event: Mapping[str, Any]) -> str:
    method = event.get("httpMethod")
    if not method:
        method = event.get("requestContext", {}).get("http", {}).get("method", "")
    return str(method).upper()


def _path(event: Mapping[str, Any]) -> str:
    path = str(event.get("path") or event.get("rawPath") or "/")
    if path == "/api" or path.startswith("/api/"):
        path = path[len("/api") :]
    return path.rstrip("/") or "/"


def _body(event: Mapping[str, Any]) -> dict[str, Any]:
    raw = event.get("body")
    if raw is None or raw == "":
        raise G2pError("bad_request", "the request body must be a JSON object")
    if event.get("isBase64Encoded"):
        try:
            raw = base64.b64decode(str(raw)).decode("utf-8")
        except (ValueError, UnicodeDecodeError) as exc:
            raise G2pError("bad_request", "the request body is not valid base64 UTF-8") from exc
    try:
        parsed = json.loads(raw) if isinstance(raw, str | bytes) else raw
    except json.JSONDecodeError as exc:
        raise G2pError("bad_request", "the request body is not valid JSON") from exc
    if not isinstance(parsed, dict):
        raise G2pError("bad_request", "the request body must be a JSON object")
    return parsed


def parse_request(body: Mapping[str, Any]) -> tuple[str, str]:
    extra = sorted(set(body) - REQUEST_KEYS)
    if extra:
        raise G2pError("bad_request", f"unexpected fields: {', '.join(extra)}")
    missing = sorted(REQUEST_KEYS - set(body))
    if missing:
        raise G2pError("bad_request", f"missing fields: {', '.join(missing)}")
    text, language = body["text"], body["language"]
    if not isinstance(text, str) or not isinstance(language, str):
        raise G2pError("bad_request", "text and language must be strings")
    if len(text) == 0:
        raise G2pError("empty_text", "text must not be empty")
    if len(text) > MAX_TEXT:
        raise G2pError("too_long", f"text must be at most {MAX_TEXT} characters")
    return text, language


def text_to_ipa(text: str, language: str) -> dict[str, Any]:
    entry = LANGUAGES.get(language)
    if entry is None:
        reason = "has no text-to-IPA engine" if language in UNSUPPORTED else "is not a supported language"
        raise G2pError("unsupported_language", f"'{language}' {reason}; use direct IPA input instead")
    words = split_words(text)
    if not words:
        raise G2pError("empty_text", "the text contains no words to convert")
    ipas = convert(entry, words)
    for word, ipa in zip(words, ipas, strict=True):
        if not ipa:
            raise G2pError("engine_failed", f"no IPA was produced for '{word}'")
        bad = non_ipa_chars(ipa)
        if bad:
            raise G2pError("engine_failed", f"'{word}' could not be fully converted ({''.join(bad)} left over)")
    return {
        "language": language,
        "ipa": " ".join(ipas),
        "words": [{"text": word, "ipa": ipa} for word, ipa in zip(words, ipas, strict=True)],
        "engine": entry.engine,
        "engineVersion": engine_version(entry.engine),
    }


def list_languages() -> dict[str, Any]:
    languages = []
    for entry in sorted(LANGUAGES.values(), key=lambda e: e.language):
        item: dict[str, str] = {"language": entry.language, "engine": entry.engine, "code": entry.code}
        if entry.note:
            item["note"] = entry.note
        languages.append(item)
    return {"languages": languages}


def handler(event: Mapping[str, Any], context: object) -> dict[str, Any]:
    method, path = _method(event), _path(event)
    if method == "OPTIONS":
        return respond(204, None)
    expected = ROUTES.get(path)
    if expected is None:
        return error_response(404, G2pError("bad_request", f"no route for {path}"))
    if method != expected:
        return error_response(405, G2pError("bad_request", f"{path} accepts {expected} only"))
    if path == "/g2p/languages":
        return respond(200, list_languages())
    try:
        text, language = parse_request(_body(event))
        return respond(200, text_to_ipa(text, language))
    except G2pError as exc:
        logger.info("rejected request: %s", exc.code)
        return error_response(422, exc)
