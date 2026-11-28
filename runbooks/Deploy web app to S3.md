# Deploy the web app to S3

Publishes `frontend/web/` at **https://bongolese.com/**. The site is served by the Bongolese
CloudFront distribution `E241EPMULUHN40` from the private bucket `bongolese-web-563334150189`
(us-east-1), both created by stack `BongoleseWeb` in `backend/infrastructure/`.
`www.bongolese.com` redirects to the bare domain.

## Preconditions

1. AWS credentials for account 563334150189 (profile `ksk`). Verify:
   `AWS_PROFILE=ksk aws sts get-caller-identity` prints that account. Run every command below with
   `AWS_PROFILE=ksk AWS_REGION=us-east-1`, because this machine's default region is us-west-2.
2. Tests pass. Verify: `cd frontend/web && npm test && npm run lint && npm run typecheck`.
3. The API base URLs, from
   [`Deploy text-to-IPA service.md`](Deploy%20text-to-IPA%20service.md):
   `https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0` (text to IPA) and
   `https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0` (contributions).
4. Stack `BongoleseWeb` exists. Check:
   `aws cloudformation describe-stacks --stack-name BongoleseWeb --query 'Stacks[0].Outputs'`.
   If it is missing, deploy it as described in the infrastructure runbook first.

## Steps

1. Build for the domain root:

   ```bash
   cd frontend/web
   rm -rf dist && VITE_G2P_BASE_URL=https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0 VITE_CONTRIBUTIONS_BASE_URL=https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0 npx vite build --base=/
   ```

   Expected: `dist/index.html` references `/assets/index-<hash>.js`, and both
   `grep -c rxtt6ffpm3 dist/assets/index-*.js` and `grep -c dxe2i7ed34 dist/assets/index-*.js`
   print 1 or more. The minified bundle can put a URL on more than one line. A build without the
   first variable falls back to IPA input only; a build without the second hides the upload form.

2. Upload. Hashed assets are immutable, and everything else is revalidated on each request:

   ```bash
   aws s3 sync dist/assets s3://bongolese-web-563334150189/assets/ --cache-control "public,max-age=31536000,immutable" --only-show-errors
   aws s3 sync dist s3://bongolese-web-563334150189/ --exclude "assets/*" --exclude "*.webmanifest" --cache-control "no-cache" --only-show-errors
   aws s3 cp dist/manifest.webmanifest s3://bongolese-web-563334150189/manifest.webmanifest --content-type application/manifest+json --cache-control no-cache --only-show-errors
   ```

3. Only if a file was ever uploaded without `no-cache` and now serves stale, invalidate it:

   ```bash
   aws cloudfront create-invalidation --distribution-id E241EPMULUHN40 --paths "/index.html" "/"
   ```

## Verify

```bash
for u in / /kit/v0/kit.json /worklets/recorder.js /manifest.webmanifest; do
  curl -s -o /dev/null -w "%{http_code} %{content_type} $u\n" "https://bongolese.com$u"
done
curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' https://www.bongolese.com/
```

Every file must return `200`, and `www` must return `301 -> https://bongolese.com/`. Then open the
site, convert a phrase, press **Decode it**, and decode it on Listen. The result must read
"Decoded and verified".

## Rollback

Old hashed assets are never deleted by these commands, so a rollback is redeploying the previous
commit's build with the same steps.

## Gotchas

- **Build with `--base=/`.** A build made for the old `/bongolese/` subpath loads nothing on the
  domain.
- **The bucket is private.** Only CloudFront can read it, through origin access control. Test
  through `https://bongolese.com`, never through an S3 URL.
- **Allowed origin.** The APIs allow only `https://bongolese.com` (`bongolese:webOrigin` in
  `backend/infrastructure/cdk.json`). Serving the app from any other host breaks text conversion
  and uploads until that value changes and the API stacks are redeployed.
- **The old test address.** `https://dpxcj177comrd.cloudfront.net/bongolese/`, on another
  project's distribution in bucket `test.tube`, now holds only a redirect object that sends
  visitors to `https://bongolese.com/`. Leave it in place for old links. Never run
  `aws s3 sync --delete` against that bucket, which holds other sites.
