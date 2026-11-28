# `backend/infrastructure/` — CDK for the CRUD plane

Infrastructure as code for the deterministic path: API Gateway, Lambdas, tables, buckets, auth,
eventing, monitoring.

## Layout

```
infrastructure/
├── cdk.json              # app command and context: account, region, web origin, throttling
├── bin/infrastructure.ts # the authoritative stack list, with the account guard
└── lib/
    ├── g2p-stack.ts           # BongoleseG2p: text-to-IPA Lambda (container image) + API Gateway
    ├── contributions-stack.ts # BongoleseContributions: private bucket, presigned uploads, email on upload
    └── web-stack.ts           # BongoleseWeb: bongolese.com — private bucket, CloudFront, ACM cert, Route 53, www redirect
```

Bongolese has no agent loop, so there is no agent plane. The domain's hosted zone (`bongolese:hostedZoneId`) and registration are in the same account. The
web app's content is deployed separately:
[`runbooks/Deploy web app to S3.md`](../../runbooks/Deploy%20web%20app%20to%20S3.md).

Deploy procedure for the API stacks:
[`runbooks/Deploy text-to-IPA service.md`](../../runbooks/Deploy%20text-to-IPA%20service.md).

## Rules

- **Keep account-bound identifiers in CDK context, never as scattered literals.** Runtime ARNs,
  table names, KMS keys, distribution IDs. A fresh-account migration must re-point them in lockstep,
  and hunting literals across 20 files is how that goes wrong.
- **Add a synth guard** that refuses to synthesize against the wrong account, rather than trusting a
  profile name. Verify the account id (`aws sts get-caller-identity`), because profile names lie.
- **Watch the 500-resource-per-stack CloudFormation ceiling.** Add a synth-time budget check well
  below it; hitting the limit mid-deploy is an outage-shaped problem.
- Validate before deploying: `npx cdk synth`, and `cdk diff --method=template` to see real churn.
