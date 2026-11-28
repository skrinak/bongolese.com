# Deploy the text-to-IPA and contributions services

Deploys both API stacks with the CDK app in `backend/infrastructure/` (account 563334150189,
us-east-1):

| Stack | What it deploys | Endpoint |
|---|---|---|
| `BongoleseG2p` | `backend/lambda/g2p/` as a container-image Lambda behind API Gateway | https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0 |
| `BongoleseContributions` | `backend/lambda/contributions/` (zip Lambda), private bucket `bongolese-contributions-563334150189`, and an EventBridge rule that emails the maintainer through SNS on each upload | https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0 |

Set `AWS_REGION=us-east-1` for any `aws` command here: this machine's default region is us-west-2.

## Preconditions

1. AWS credentials for account 563334150189. Verify: `aws sts get-caller-identity`. The CDK app
   refuses to synthesize against any other account.
2. A running Docker engine that can build arm64 images. Verify: `docker info --format '{{.Architecture}}'`
   prints `aarch64`. On this Mac: `colima start --cpu 4 --memory 6 --arch aarch64`.
3. Handler checks pass. Verify:
   `cd backend/lambda/g2p && uv run pytest && uv run ruff check && uv run mypy --strict g2p`.
4. The account is bootstrapped for CDK in us-east-1 (done on 2026-11-27). Check:
   `aws cloudformation describe-stacks --stack-name CDKToolkit --region us-east-1`. If it is
   missing: `cd backend/infrastructure && npx cdk bootstrap aws://563334150189/us-east-1`.

## Steps

1. Preview the change:

   ```bash
   cd backend/infrastructure
   npm install
   BONGOLESE_NOTIFY_EMAIL=<maintainer address> npx cdk diff --method=template
   ```

2. Deploy. This builds the image, pushes it to the bootstrap ECR repository, and updates the
   stack:

   ```bash
   BONGOLESE_NOTIFY_EMAIL=<maintainer address> npx cdk deploy --all --require-approval never
   ```

   Expected: outputs `BongoleseG2p.G2pBaseUrl` and `BongoleseContributions.ContributionsBaseUrl`.

3. If either base URL changed, rebuild and redeploy the web app
   ([`Deploy web app to S3.md`](Deploy%20web%20app%20to%20S3.md): `VITE_G2P_BASE_URL`,
   `VITE_CONTRIBUTIONS_BASE_URL`).
4. After a first deploy of `BongoleseContributions`, the recipient must click **Confirm
   subscription** in the email from AWS Notifications. Until then, no upload emails are delivered.
   Check: `aws sns list-subscriptions-by-topic --topic-arn arn:aws:sns:us-east-1:563334150189:bongolese-contributions`
   must show a subscription ARN, not `PendingConfirmation`.

## Verify

```bash
API=https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0
curl -s -X POST $API/g2p -H 'Content-Type: application/json' -d '{"text":"Hello, world!","language":"eng"}'
curl -s -o /dev/null -w '%{http_code}\n' $API/g2p/languages
curl -s -D - -o /dev/null -X OPTIONS $API/g2p -H 'Origin: https://dpxcj177comrd.cloudfront.net' -H 'Access-Control-Request-Method: POST' | grep -i access-control-allow-origin
```

The first command must return IPA from `espeak-ng 1.52.0`, the second must print `200`, and the
third must echo the CloudFront origin.

Contributions: `curl -s https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0/contributions/instruments`
must list instruments. To test the full path, upload a file through the Help page, check that it
appears in the bucket and that the email arrives, then delete the test objects.

## Rollback

Redeploy the previous commit with the same steps. CDK rolls the stack back by itself if a deploy
fails. To remove the service entirely: `npx cdk destroy BongoleseG2p`. The web app then falls back
to IPA input.

## Gotchas

- **The notification address is not in the repository.** Pass it as `BONGOLESE_NOTIFY_EMAIL`, or
  synthesis stops with an error. Use the same address as the current subscription. A different
  one replaces the subscription and sends a new confirmation email.

- **Allowed origin.** CORS allows only `bongolese:webOrigin` from `cdk.json`, so a new web host
  needs that value changed and a redeploy. The local dev server doesn't need it, because it runs
  the handler itself.
- **Throttling.** It is set to 5 requests a second with a burst of 10 (`cdk.json`). Raise it there
  if real use needs more.
- **Cold starts.** The first request after an idle spell took about 3 s on 2026-11-27, against
  0.3 s warm.
- **Version drift.** The image uses Debian trixie's eSpeak NG 1.52.0, the version M0 measured. A
  base-image change can move it, so check `engineVersion` in the response after rebuilding.
