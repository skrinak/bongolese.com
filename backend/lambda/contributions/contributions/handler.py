"""API Gateway handler for Bongolese sample contributions.

POST /contributions validates the metadata and the contributor's CC0 consent, writes a JSON
sidecar next to the upload key, and returns a presigned POST the browser uses to send the audio
directly to the private contributions bucket. An EventBridge rule on that bucket emails the
maintainer when the audio lands.

Environment: CONTRIBUTIONS_BUCKET (required), ALLOWED_ORIGIN (CORS), UPLOAD_EXPIRY_S.

Tests: uv run --project backend/lambda/contributions pytest
"""

from __future__ import annotations

import json
import logging
import os
from datetime import UTC, datetime
from typing import Any

import boto3
from botocore.config import Config

from contributions.agreement import CURRENT
from contributions.validation import INSTRUMENTS, MAX_BYTES, Contribution, ValidationError, parse, slug

log = logging.getLogger(__name__)
log.setLevel(logging.INFO)

_s3: Any = None


def s3_client() -> Any:
    global _s3
    if _s3 is None:
        _s3 = boto3.client("s3", config=Config(signature_version="s3v4"))
    return _s3


def _headers() -> dict[str, str]:
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": os.environ.get("ALLOWED_ORIGIN", "*"),
        "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
        "Vary": "Origin",
    }


def _response(status: int, body: dict[str, object]) -> dict[str, object]:
    return {"statusCode": status, "headers": _headers(), "body": json.dumps(body)}


def object_key(c: Contribution, now: datetime) -> str:
    return (
        f"contributions/{now:%Y/%m/%d}/{c.submission_id}/"
        f"{slug(c.instrument)}/{slug(c.stroke)}-take{c.take:03d}.{c.extension}"
    )


def sidecar(c: Contribution, key: str, now: datetime, source_ip: str | None) -> dict[str, object]:
    return {
        "submissionId": c.submission_id,
        "receivedAt": now.isoformat(),
        "audioKey": key,
        "instrument": c.instrument,
        "instrumentLabel": INSTRUMENTS[c.instrument],
        "stroke": c.stroke,
        "take": c.take,
        "originalFileName": c.file_name,
        "contentType": c.content_type,
        "declaredSize": c.size,
        "contributorName": c.contributor_name,
        "contributorEmail": c.contributor_email,
        "notes": c.notes,
        "licence": c.agreement.licence,
        "agreement": {
            "name": "Bongolese Contributor Agreement",
            "version": c.agreement.version,
            "sha256": c.agreement.sha256,
            "document": c.agreement.document,
            "effective": c.agreement.effective,
            "acceptedAt": now.isoformat(),
        },
        "sourceIp": source_ip,
    }


def handle_contribution(body: dict[str, object], source_ip: str | None, now: datetime) -> dict[str, object]:
    bucket = os.environ["CONTRIBUTIONS_BUCKET"]
    c = parse(body)
    key = object_key(c, now)
    client = s3_client()
    client.put_object(
        Bucket=bucket,
        Key=f"{key}.json",
        Body=json.dumps(sidecar(c, key, now, source_ip), indent=2, ensure_ascii=False).encode("utf-8"),
        ContentType="application/json",
    )
    post = client.generate_presigned_post(
        Bucket=bucket,
        Key=key,
        Fields={"Content-Type": c.content_type},
        Conditions=[{"Content-Type": c.content_type}, ["content-length-range", 1, MAX_BYTES]],
        ExpiresIn=int(os.environ.get("UPLOAD_EXPIRY_S", "900")),
    )
    log.info("issued upload %s (%s, %d bytes declared)", key, c.content_type, c.size)
    return {"submissionId": c.submission_id, "key": key, "upload": {"url": post["url"], "fields": post["fields"]}}


def handler(event: dict[str, Any], context: object) -> dict[str, object]:
    method = str(event.get("httpMethod", "")).upper()
    path = str(event.get("path", "")).removeprefix("/api")
    if method == "OPTIONS":
        return {"statusCode": 204, "headers": _headers(), "body": ""}
    if path.rstrip("/") == "/contributions/instruments" and method == "GET":
        return _response(
            200,
            {
                "instruments": [{"id": k, "label": v} for k, v in INSTRUMENTS.items()],
                "maxBytes": MAX_BYTES,
                "agreement": {"version": CURRENT.version, "sha256": CURRENT.sha256, "licence": CURRENT.licence},
            },
        )
    if path.rstrip("/") != "/contributions" or method != "POST":
        return _response(404, {"error": "not_found", "message": "No such route."})
    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "bad_request", "message": "The request body is not JSON."})
    if not isinstance(body, dict):
        return _response(400, {"error": "bad_request", "message": "The request body must be a JSON object."})
    source_ip = (event.get("requestContext") or {}).get("identity", {}).get("sourceIp")
    try:
        return _response(200, handle_contribution(body, source_ip, datetime.now(UTC)))
    except ValidationError as error:
        return _response(422, {"error": "invalid", "field": error.field, "message": error.message})
    except Exception:
        log.exception("contribution failed")
        return _response(
            500, {"error": "server_error", "message": "The upload could not be prepared. Try again later."}
        )
