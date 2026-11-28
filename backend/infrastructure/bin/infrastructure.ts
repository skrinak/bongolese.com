import { App } from "aws-cdk-lib";
import { ContributionsStack } from "../lib/contributions-stack.js";
import { G2pStack } from "../lib/g2p-stack.js";

const app = new App();

function context(key: string): string {
  const value: unknown = app.node.tryGetContext(key);
  if (value === undefined || value === null || value === "") throw new Error(`missing CDK context ${key}`);
  return String(value);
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
  notifyEmail: context("bongolese:notifyEmail"),
  rateLimit: Number(context("bongolese:contributionsRateLimit")),
  burstLimit: Number(context("bongolese:contributionsBurstLimit")),
});
