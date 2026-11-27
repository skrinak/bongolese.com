"""Run the Lambda handler once, outside Lambda, for the frontend's dev server.

Reads one JSON object `{"method", "path", "body"}` from stdin, where `body` is the raw request
body as a string (an object is also accepted), calls g2p.handler.handler with an API Gateway
REST proxy event, and writes the handler's response (`statusCode`, `headers`, `body`) as JSON
to stdout. Logs go to stderr.

    echo '{"method":"POST","path":"/api/g2p","body":"{\\"text\\":\\"hello\\",\\"language\\":\\"eng\\"}"}' \\
      | uv run --project backend/lambda/g2p python -m g2p.local
"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any

from g2p.errors import G2pError
from g2p.handler import error_response, handler


def event_from(request: dict[str, Any]) -> dict[str, Any]:
    body = request.get("body")
    if isinstance(body, dict | list):
        body = json.dumps(body, ensure_ascii=False)
    return {
        "httpMethod": str(request.get("method", "GET")),
        "path": str(request.get("path", "/")),
        "headers": {},
        "body": body,
        "isBase64Encoded": False,
    }


def main() -> int:
    logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
    try:
        request = json.loads(sys.stdin.read())
    except json.JSONDecodeError:
        request = None
    if not isinstance(request, dict):
        response = error_response(400, G2pError("bad_request", "stdin must be one JSON object"))
        sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
        return 1
    response = handler(event_from(request), None)
    sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
