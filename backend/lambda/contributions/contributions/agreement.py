"""The contributor agreement versions the service accepts. Library module; see contributions.handler.

Each entry is the SHA-256 of the agreement file named in its `document` field;
tests/test_agreement.py checks it against that file.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Agreement:
    version: str
    sha256: str
    licence: str
    effective: str
    document: str


AGREEMENTS: dict[str, Agreement] = {
    "1.0": Agreement(
        version="1.0",
        sha256="bea00666dbc03a60dc3ccbf850e2a67465667ea5002ffae845a641402b8326a4",
        licence="CC0-1.0",
        effective="2026-11-27",
        document="specs/legal/contributor-agreement.v1.md",
    ),
}

CURRENT = AGREEMENTS["1.0"]
