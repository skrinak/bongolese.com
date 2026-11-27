"""The error type every rejected request raises; codes are the `Error.error` enum in the contract.

Library module; see g2p.handler.
"""

from __future__ import annotations

from typing import Literal

ErrorCode = Literal["unsupported_language", "empty_text", "too_long", "bad_request", "engine_failed"]


class G2pError(Exception):
    def __init__(self, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.code: ErrorCode = code
        self.message = message
