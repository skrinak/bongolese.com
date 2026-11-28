import { App } from "aws-cdk-lib";
import { ContributionsStack } from "../lib/contributions-stack.js";
import { G2pStack } from "../lib/g2p-stack.js";
import { WebStack } from "../lib/web-stack.js";

const app = new App();

function context(key: string): string {
  const value: unknown = app.node.tryGetContext(key);
  if (value === undefined || value === null || value === "") throw new Error(`missing CDK context ${key}`);
  return String(value);
}

function notifyEmail(): string {
  const value = process.env.BONGOLESE_NOTIFY_EMAIL ?? app.node.tryGetContext("bongolese:notifyEmail");
  if (typeof value !== "string" || !value.includes("@")) {
    throw new Error("Set BONGOLESE_NOTIFY_EMAIL to the contributions notification address. It is kept out of the repository, which is public.");
  }
  return value;
}

const account = context("bongolese:account");
const region = context("bongolese:region");
const actual = process.env.CDK_DEFAULT_ACCOUNT;
if (actual !== undefined && actual !== account) {
  throw new Error(`Refusing to synthesize: credentials are for account ${actual}, but cdk.json targets ${account}.`);
}

new G2pStack(app, "BongoleseG2p", {
  env: { account, region },
  description: "Bongolese text-to-IPA service: API Gateway + Lambda (eSpeak NG, Epitran)",
  webOrigin: context("bongolese:webOrigin"),
  rateLimit: Number(context("bongolese:g2pRateLimit")),
  burstLimit: Number(context("bongolese:g2pBurstLimit")),
});

new ContributionsStack(app, "BongoleseContributions", {
  env: { account, region },
  description: "Bongolese sample contributions: private bucket, presigned uploads, email on upload",
  webOrigins: [context("bongolese:webOrigin"), context("bongolese:devOrigin")],
  notifyEmail: notifyEmail(),
  rateLimit: Number(context("bongolese:contributionsRateLimit")),
  burstLimit: Number(context("bongolese:contributionsBurstLimit")),
});

new WebStack(app, "BongoleseWeb", {
  env: { account, region },
  description: "Bongolese web app: private S3 bucket, CloudFront, certificate and DNS for the domain",
  domainName: context("bongolese:domainName"),
  hostedZoneId: context("bongolese:hostedZoneId"),
});
