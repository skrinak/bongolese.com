"""Shared fixtures for the g2p tests.

uv run --project backend/lambda/g2p pytest
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from g2p.handler import handler

REPO_ROOT = Path(__file__).resolve().parents[4]
CODEBOOK = REPO_ROOT / "specs" / "timelines" / "codebook.v0.json"

needs_espeak = pytest.mark.skipif(shutil.which("espeak-ng") is None, reason="espeak-ng is not installed")


def call(method: str, path: str, body: Any = None) -> tuple[int, Any]:
    raw = body if isinstance(body, str) or body is None else json.dumps(body, ensure_ascii=False)
    response = handler({"httpMethod": method, "path": path, "body": raw, "isBase64Encoded": False}, None)
    payload = json.loads(response["body"]) if response["body"] else None
    return int(response["statusCode"]), payload


def convert(text: str, language: str) -> dict[str, Any]:
    status, payload = call("POST", "/g2p", {"text": text, "language": language})
    assert status == 200, payload
    assert isinstance(payload, dict)
    return payload


@pytest.fixture(scope="session")
def codebook_languages() -> list[str]:
    data = json.loads(CODEBOOK.read_text(encoding="utf-8"))
    return [str(entry["language"]) for entry in data["entries"]]
