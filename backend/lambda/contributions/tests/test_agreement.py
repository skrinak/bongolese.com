import hashlib
from pathlib import Path

from contributions.agreement import AGREEMENTS

REPO = Path(__file__).resolve().parents[4]


def test_agreement_hashes_match_the_published_texts() -> None:
    for agreement in AGREEMENTS.values():
        text = (REPO / agreement.document).read_bytes()
        assert hashlib.sha256(text).hexdigest() == agreement.sha256, agreement.document
