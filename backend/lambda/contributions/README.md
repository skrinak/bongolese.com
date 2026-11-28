# `backend/lambda/contributions/` — sample contributions

The deterministic Lambda behind the Help page's contribution form. It never touches the audio
itself; the browser uploads straight to S3.

## Flow

1. The browser sends `POST /contributions` with the instrument, stroke, take number, file name,
   type and size, the optional name, email and notes, `consent: true`, and the accepted
   agreement's `agreementVersion` and `agreementSha256`.
2. The handler validates everything (`contributions/validation.py`). It rejects any agreement
   version or hash not listed in `contributions/agreement.py`. It writes a JSON sidecar recording
   the metadata, the licence and the accepted agreement (version, hash, effective date, acceptance
   time) at `<audio key>.json`, then returns a presigned POST:
   - audio types only
   - 1 byte to 25 MB
   - valid for 15 minutes
3. The browser posts the file to the private bucket `bongolese-contributions-563334150189`.
4. An EventBridge rule matches the new audio object and publishes a message to SNS topic
   `bongolese-contributions`, which emails the maintainer. The address is supplied at deploy time
   (`BONGOLESE_NOTIFY_EMAIL`) and is kept out of this public repository.

Keys: `contributions/YYYY/MM/DD/<submission id>/<instrument>/<stroke>-takeNNN.<ext>`. A
submission's takes share one submission id.

| Route | Purpose |
|---|---|
| `POST /contributions` | Validate and issue an upload |
| `GET /contributions/instruments` | The instrument list the form shows, and the current agreement version and hash |

The agreement text is [`specs/legal/contributor-agreement.v1.md`](../../../specs/legal/contributor-agreement.v1.md).
`tests/test_agreement.py` fails if its hash differs from `agreement.py`. A new version is a new
file plus a new `AGREEMENTS` entry; a published version is never edited.

## Running it

```bash
cd backend/lambda/contributions
uv run pytest
uv run ruff check && uv run mypy --strict contributions
```

The handler has no runtime dependencies beyond boto3, which the Lambda Python runtime provides.

## Deployment

Stack `BongoleseContributions` in [`backend/infrastructure/`](../../infrastructure/). Procedure:
[`runbooks/Deploy text-to-IPA service.md`](../../../runbooks/Deploy%20text-to-IPA%20service.md),
which deploys both API stacks.

- **Bucket:** all public access blocked, S3-managed encryption, TLS enforced, retained when the
  stack is deleted.
- **Handler permissions:** it can only put objects under `contributions/`.
- **CORS:** the CloudFront web origin and `http://localhost:5173`.
- **Throttling:** 2 requests a second, with a burst of 5.

## Reviewing contributions

```bash
AWS_REGION=us-east-1 aws s3 ls s3://bongolese-contributions-563334150189/contributions/ --recursive
AWS_REGION=us-east-1 aws s3 cp s3://bongolese-contributions-563334150189/<key>.json -
```

Contributor names and emails are personal data. Use them only for credits and for questions about
the recording.
