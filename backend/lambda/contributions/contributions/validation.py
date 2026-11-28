"""Validation of a sample-contribution request. Library module; see contributions.handler."""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass

from contributions.agreement import AGREEMENTS, Agreement

INSTRUMENTS: dict[str, str] = {
    "tabla": "Tabla",
    "pakhawaj": "Pakhawaj",
    "mridangam": "Mridangam",
    "ghatam": "Ghatam",
    "kanjira": "Kanjira",
    "morsing": "Morsing",
    "dholak": "Dholak",
    "dhol": "Dhol",
    "thavil": "Thavil",
    "chenda": "Chenda",
    "nagara": "Nagara",
    "khol": "Khol",
    "damaru": "Damaru",
    "manjira": "Manjira or jhanj",
    "bongos": "Bongos",
    "congas": "Congas",
    "djembe": "Djembe",
    "talking-drum": "Talking drum",
    "cajon": "Cajón",
    "frame-drum": "Frame drum",
    "drum-kit": "Drum kit",
    "other": "Other",
}

CONTENT_TYPES: dict[str, str] = {
    "audio/wav": "wav",
    "audio/x-wav": "wav",
    "audio/wave": "wav",
    "audio/vnd.wave": "wav",
    "audio/flac": "flac",
    "audio/x-flac": "flac",
    "audio/aiff": "aiff",
    "audio/x-aiff": "aiff",
    "audio/mpeg": "mp3",
    "audio/mp4": "m4a",
    "audio/x-m4a": "m4a",
    "audio/ogg": "ogg",
    "audio/webm": "webm",
}

MAX_BYTES = 25 * 1024 * 1024
EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[A-Za-z]{2,}$")


class ValidationError(Exception):
    def __init__(self, field: str, message: str) -> None:
        super().__init__(message)
        self.field = field
        self.message = message


@dataclass(frozen=True)
class Contribution:
    submission_id: str
    instrument: str
    stroke: str
    file_name: str
    content_type: str
    extension: str
    size: int
    take: int
    contributor_name: str | None
    contributor_email: str | None
    notes: str | None
    agreement: Agreement


def slug(value: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return s[:40] or "untitled"


def _text(body: dict[str, object], field: str, limit: int, required: bool) -> str | None:
    raw = body.get(field)
    if raw is None or (isinstance(raw, str) and raw.strip() == ""):
        if required:
            raise ValidationError(field, f"{field} is required.")
        return None
    if not isinstance(raw, str):
        raise ValidationError(field, f"{field} must be text.")
    value = raw.strip()
    if len(value) > limit:
        raise ValidationError(field, f"{field} must be at most {limit} characters.")
    return value


def parse(body: dict[str, object]) -> Contribution:
    if body.get("consent") is not True:
        raise ValidationError("consent", "You must accept the Bongolese Contributor Agreement to upload.")
    version = body.get("agreementVersion")
    agreement = AGREEMENTS.get(version) if isinstance(version, str) else None
    if agreement is None:
        raise ValidationError(
            "agreementVersion",
            "The service no longer accepts this agreement version. Reload the page.",
        )
    if body.get("agreementSha256") != agreement.sha256:
        raise ValidationError(
            "agreementSha256", "The agreement text you accepted does not match the published version. Reload the page."
        )
    instrument = _text(body, "instrument", 40, True) or ""
    if instrument not in INSTRUMENTS:
        raise ValidationError("instrument", "Unknown instrument.")
    stroke = _text(body, "stroke", 60, True) or ""
    file_name = _text(body, "fileName", 200, True) or ""
    content_type = (_text(body, "contentType", 60, True) or "").lower()
    extension = CONTENT_TYPES.get(content_type)
    if extension is None:
        raise ValidationError("contentType", "Upload WAV, FLAC, AIFF, MP3, M4A, OGG or WebM audio.")
    size = body.get("size")
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        raise ValidationError("size", "size must be a positive number of bytes.")
    if size > MAX_BYTES:
        raise ValidationError("size", f"Each file must be at most {MAX_BYTES // (1024 * 1024)} MB.")
    take = body.get("take", 1)
    if not isinstance(take, int) or isinstance(take, bool) or not 1 <= take <= 200:
        raise ValidationError("take", "take must be between 1 and 200.")
    email = _text(body, "contributorEmail", 254, False)
    if email is not None and not EMAIL.match(email):
        raise ValidationError("contributorEmail", "That email address does not look valid.")
    submission = body.get("submissionId")
    if submission is None:
        submission_id = str(uuid.uuid4())
    else:
        try:
            submission_id = str(uuid.UUID(str(submission)))
        except ValueError as error:
            raise ValidationError("submissionId", "submissionId is not valid.") from error
    return Contribution(
        submission_id=submission_id,
        instrument=instrument,
        stroke=stroke,
        file_name=file_name,
        content_type=content_type,
        extension=extension,
        size=size,
        take=take,
        contributor_name=_text(body, "contributorName", 80, False),
        contributor_email=email,
        notes=_text(body, "notes", 1000, False),
        agreement=agreement,
    )
