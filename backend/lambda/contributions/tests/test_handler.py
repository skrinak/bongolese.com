import json
from datetime import UTC, datetime
from typing import Any

import pytest

from contributions import handler as h
from contributions.agreement import CURRENT
from contributions.validation import ValidationError, parse


class FakeS3:
    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def put_object(self, **kw: Any) -> None:
        self.objects[kw["Key"]] = kw["Body"]

    def generate_presigned_post(self, **kw: Any) -> dict[str, Any]:
        return {"url": f"https://example.invalid/{kw['Bucket']}", "fields": {"key": kw["Key"], **kw["Fields"]}}


def valid(**over: object) -> dict[str, object]:
    body: dict[str, object] = {
        "instrument": "tabla",
        "stroke": "Na (dayan, open)",
        "fileName": "na_01.wav",
        "contentType": "audio/wav",
        "size": 120_000,
        "take": 1,
        "consent": True,
        "agreementVersion": "1.0",
        "agreementSha256": CURRENT.sha256,
    }
    body.update(over)
    return body


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> FakeS3:
    s3 = FakeS3()
    monkeypatch.setattr(h, "_s3", s3)
    monkeypatch.setenv("CONTRIBUTIONS_BUCKET", "bucket")
    monkeypatch.setenv("ALLOWED_ORIGIN", "https://app.example")
    return s3


def event(method: str, path: str, body: object | None = None) -> dict[str, Any]:
    return {
        "httpMethod": method,
        "path": path,
        "body": None if body is None else json.dumps(body),
        "requestContext": {"identity": {"sourceIp": "203.0.113.9"}},
    }


def test_issues_upload_and_writes_sidecar(fake: FakeS3) -> None:
    r = h.handler(event("POST", "/contributions", valid(contributorName="Asha")), None)
    assert r["statusCode"] == 200
    body = json.loads(str(r["body"]))
    assert body["key"].endswith("/tabla/na-dayan-open-take001.wav")
    assert body["upload"]["fields"]["Content-Type"] == "audio/wav"
    meta = json.loads(fake.objects[body["key"] + ".json"])
    assert meta["licence"] == "CC0-1.0" and meta["contributorName"] == "Asha"
    assert meta["agreement"]["version"] == "1.0" and meta["agreement"]["sha256"] == CURRENT.sha256
    assert r["headers"]["Access-Control-Allow-Origin"] == "https://app.example"  # type: ignore[index]


def test_reuses_submission_id(fake: FakeS3) -> None:
    first = json.loads(str(h.handler(event("POST", "/contributions", valid()), None)["body"]))
    second = json.loads(
        str(h.handler(event("POST", "/contributions", valid(take=2, submissionId=first["submissionId"])), None)["body"])
    )
    assert second["submissionId"] == first["submissionId"]
    assert second["key"].endswith("take002.wav")


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"consent": False}, "consent"),
        ({"instrument": "kazoo"}, "instrument"),
        ({"contentType": "video/mp4"}, "contentType"),
        ({"size": 30 * 1024 * 1024}, "size"),
        ({"stroke": ""}, "stroke"),
        ({"contributorEmail": "not-an-email"}, "contributorEmail"),
        ({"submissionId": "nope"}, "submissionId"),
        ({"agreementVersion": "0.9"}, "agreementVersion"),
        ({"agreementSha256": "0" * 64}, "agreementSha256"),
    ],
)
def test_rejects_invalid(fake: FakeS3, override: dict[str, object], field: str) -> None:
    r = h.handler(event("POST", "/contributions", valid(**override)), None)
    assert r["statusCode"] == 422
    assert json.loads(str(r["body"]))["field"] == field
    assert fake.objects == {}


def test_lists_instruments_and_handles_preflight(fake: FakeS3) -> None:
    r = h.handler(event("GET", "/contributions/instruments"), None)
    assert r["statusCode"] == 200 and any(i["id"] == "mridangam" for i in json.loads(str(r["body"]))["instruments"])
    assert h.handler(event("OPTIONS", "/contributions"), None)["statusCode"] == 204
    assert h.handler(event("GET", "/nope"), None)["statusCode"] == 404


def test_key_layout() -> None:
    c = parse(valid(instrument="mridangam", stroke="Tha"))
    key = h.object_key(c, datetime(2026, 11, 27, tzinfo=UTC))
    assert key.startswith("contributions/2026/11/27/") and key.endswith("/mridangam/tha-take001.wav")


def test_parse_requires_consent() -> None:
    with pytest.raises(ValidationError):
        parse(valid(consent="yes"))
