# Deploy the web app to S3

Publishes `frontend/web/` as a static site at
**https://dpxcj177comrd.cloudfront.net/bongolese/**, served by CloudFront distribution
`E3GYOKCU59QU2W` from the website endpoint of bucket `test.tube` (us-east-1).

## Preconditions

1. AWS CLI credentials for account 563334150189 with write access to `s3://test.tube/bongolese/`.
   Verify: `aws sts get-caller-identity` prints that account.
2. Tests pass. Verify: `cd frontend/web && npm test && npm run lint && npm run typecheck`.
3. The text-to-IPA and contributions base URLs, from
   [`Deploy text-to-IPA service.md`](Deploy%20text-to-IPA%20service.md). The current one is
   `https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0` and
   `https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0`.

## Steps

1. Build with the subpath as the base:

   ```bash
   cd frontend/web
   rm -rf dist && VITE_G2P_BASE_URL=https://rxtt6ffpm3.execute-api.us-east-1.amazonaws.com/v0 VITE_CONTRIBUTIONS_BASE_URL=https://dxe2i7ed34.execute-api.us-east-1.amazonaws.com/v0 npx vite build --base=/bongolese/
   ```

   Expected: `dist/index.html` references `/bongolese/assets/index-<hash>.js`, and both
   `grep -c rxtt6ffpm3 dist/assets/index-*.js` and `grep -c dxe2i7ed34 dist/assets/index-*.js`
   print 1 or more. The minified bundle can put a URL on more than one line. A build without the variable falls back to
   IPA input only, and one without the contributions URL hides the upload form.

2. Upload. Hashed assets are immutable, and everything else is revalidated on each request:

   ```bash
   aws s3 sync dist/assets s3://test.tube/bongolese/assets/ --cache-control "public,max-age=31536000,immutable" --only-show-errors
   aws s3 sync dist s3://test.tube/bongolese/ --exclude "assets/*" --exclude "*.webmanifest" --cache-control "no-cache" --only-show-errors
   aws s3 cp dist/manifest.webmanifest s3://test.tube/bongolese/manifest.webmanifest --content-type application/manifest+json --cache-control no-cache --only-show-errors
   ```

3. If an earlier deploy's `index.html` was cached without `no-cache`, invalidate it:

   ```bash
   aws cloudfront create-invalidation --distribution-id E3GYOKCU59QU2W --paths "/bongolese/" "/bongolese/index.html"
   ```

## Verify

```bash
for u in "" kit/v0/kit.json worklets/recorder.js manifest.webmanifest; do
  curl -s -o /dev/null -w "%{http_code} %{content_type} /bongolese/$u\n" "https://dpxcj177comrd.cloudfront.net/bongolese/$u"
done
```

Every line must be `200`. Then open the URL, press **Decode it** on Compose and
**Decode the phrase from Compose** on Listen. The result must read "Decoded and verified".

## Rollback

Old hashed assets are never deleted by these commands, so a rollback is redeploying the previous
commit's build with the same steps.

## Gotchas

- **Use hash routes** (`#/listen`). The bucket's error document is the root site's `index.html`,
  so a path like `/bongolese/listen` would load a different site.
- **Use the CloudFront URL for HTTPS.** The S3 website endpoint serves plain HTTP only, and the
  bucket name's dot breaks S3's wildcard HTTPS certificate.
- **Never run `aws s3 sync --delete` against the bucket root.** It holds many other sites. Keep
  every command scoped to `bongolese/`.
