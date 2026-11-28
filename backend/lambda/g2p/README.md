# `backend/lambda/g2p/` — the text-to-IPA service

The deterministic Lambda handler that turns text in a supported language into IPA. It implements
[`specs/api/openapi/g2p.v0.yaml`](../../../specs/api/openapi/g2p.v0.yaml) and is the only place
eSpeak NG runs: under decision D2 its GPL licence stays on the server and no client ships it. No
model call and no agent code.

## What is here

| Path | Holds |
|---|---|
| `g2p/handler.py` | `handler(event, context)` for an API Gateway REST proxy event: `POST /g2p`, `GET /g2p/languages`, CORS preflight. An `/api` prefix is tolerated |
| `g2p/languages.py` | Which engine converts which codebook language, from the M0 bake-off |
| `g2p/engines.py` | eSpeak NG (subprocess) and Epitran (in-process) runners |
| `g2p/text.py` | Word splitting and the clean-up that makes engine output contract-clean IPA |
| `g2p/local.py` | Runs the handler once from stdin; the frontend's dev server spawns it per request |
| `tests/` | Contract shape, routing, error cases and per-engine behaviour |

## Languages

Language ids are the `language` values in
[`specs/timelines/codebook.v0.json`](../../../specs/timelines/codebook.v0.json). The engine per
language is the best measured in M0
([`decisions/evals/2026-11-27-g2p-bakeoff.md`](../../../decisions/evals/2026-11-27-g2p-bakeoff.md)),
or, for languages M0 did not measure, the engine that supports it. CharsiuG2P measured best for
French, Hindi and Mandarin but is not deployed, because it is too heavy for Lambda for now.

| Engine | Languages |
|---|---|
| eSpeak NG | eng, fra, por, arb, hin, rus, cmn (tones dropped) |
| Epitran | spa, tur, yor, swh, zul, amh, hau, jpn (kana only; kanji rejected) |
| None, so direct IPA input only | ewe, lin, fon, twi, kon, und |

`GET /g2p/languages` returns the same table with a note per language.

## Running it

Prerequisites: `uv`, and `espeak-ng` on `PATH` (`brew install espeak-ng`), or `ESPEAK_NG_BIN` set
to its location.

```bash
uv run --project backend/lambda/g2p pytest
uv run --project backend/lambda/g2p ruff check backend/lambda/g2p
uv run --project backend/lambda/g2p mypy backend/lambda/g2p/g2p backend/lambda/g2p/tests

echo '{"method":"POST","path":"/api/g2p","body":"{\"text\":\"hello\",\"language\":\"eng\"}"}' \
  | uv run --project backend/lambda/g2p python -m g2p.local
```

`g2p.local` reads `{"method", "path", "body"}` from stdin and writes the handler's response
(`statusCode`, `headers`, `body`) as JSON to stdout. Each run is a new process, so Epitran languages
take about a second while their maps load; a warm Lambda keeps them cached.

| Environment variable | Default | Purpose |
|---|---|---|
| `ESPEAK_NG_BIN` | `espeak-ng` | eSpeak NG executable |
| `G2P_ALLOWED_ORIGIN` | `*` | `Access-Control-Allow-Origin` value |

## Deployment

Deployed as container-image Lambda `bongolese-g2p` (arm64, 1 GB, 20 s timeout) behind API Gateway
stage `v0`, by stack `BongoleseG2p` in [`backend/infrastructure/`](../../infrastructure/).
Procedure: [`runbooks/Deploy text-to-IPA service.md`](../../../runbooks/Deploy%20text-to-IPA%20service.md).

- **Image** ([`Dockerfile`](Dockerfile)): Debian trixie Python 3.12, `espeak-ng` 1.52.0 from Debian,
  this package's locked dependencies installed with uv, and `awslambdaric` as the entrypoint.
  Bytecode is precompiled because Lambda's filesystem is read-only.
- **IAM:** the function role has only `AWSLambdaBasicExecutionRole`, for logging.
- **CORS and throttling:** `G2P_ALLOWED_ORIGIN` and API Gateway CORS are both set to the web
  app's origin from `cdk.json`. Throttling is 5 requests a second, with a burst of 10.
