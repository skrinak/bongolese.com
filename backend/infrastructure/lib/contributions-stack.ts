import { fileURLToPath } from "node:url";
import { CfnOutput, Duration, RemovalPolicy, Stack, Tags, type StackProps } from "aws-cdk-lib";
import { EndpointType, LambdaIntegration, MethodLoggingLevel, RestApi } from "aws-cdk-lib/aws-apigateway";
import { Rule, RuleTargetInput, EventField } from "aws-cdk-lib/aws-events";
import { SnsTopic } from "aws-cdk-lib/aws-events-targets";
import { Architecture, Code, Function as LambdaFunction, Runtime } from "aws-cdk-lib/aws-lambda";
import { LogGroup, RetentionDays } from "aws-cdk-lib/aws-logs";
import { BlockPublicAccess, Bucket, BucketEncryption, HttpMethods, ObjectOwnership } from "aws-cdk-lib/aws-s3";
import { Topic } from "aws-cdk-lib/aws-sns";
import { EmailSubscription } from "aws-cdk-lib/aws-sns-subscriptions";
import type { Construct } from "constructs";

export interface ContributionsStackProps extends StackProps {
  webOrigins: string[];
  notifyEmail: string;
  rateLimit: number;
  burstLimit: number;
}

const AUDIO_SUFFIXES = [".wav", ".flac", ".aiff", ".mp3", ".m4a", ".ogg", ".webm"];

export class ContributionsStack extends Stack {
  constructor(scope: Construct, id: string, props: ContributionsStackProps) {
    super(scope, id, props);
    Tags.of(this).add("project", "bongolese");

    const bucket = new Bucket(this, "ContributionsBucket", {
      bucketName: `bongolese-contributions-${this.account}`,
      blockPublicAccess: BlockPublicAccess.BLOCK_ALL,
      encryption: BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      objectOwnership: ObjectOwnership.BUCKET_OWNER_ENFORCED,
      eventBridgeEnabled: true,
      removalPolicy: RemovalPolicy.RETAIN,
      cors: [{ allowedOrigins: props.webOrigins, allowedMethods: [HttpMethods.POST], allowedHeaders: ["*"], maxAge: 3600 }],
    });

    const logGroup = new LogGroup(this, "ContributionsLogs", {
      logGroupName: "/aws/lambda/bongolese-contributions",
      retention: RetentionDays.ONE_MONTH,
      removalPolicy: RemovalPolicy.DESTROY,
    });

    const fn = new LambdaFunction(this, "ContributionsFunction", {
      functionName: "bongolese-contributions",
      description: "Validates Bongolese sample contributions and issues presigned uploads",
      runtime: Runtime.PYTHON_3_12,
      architecture: Architecture.ARM_64,
      handler: "contributions.handler.handler",
      code: Code.fromAsset(fileURLToPath(new URL("../../lambda/contributions", import.meta.url)), {
        exclude: [".venv", ".venv/**", "tests", "tests/**", "**/__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", "uv.lock", "pyproject.toml", "README.md"],
      }),
      memorySize: 256,
      timeout: Duration.seconds(10),
      logGroup,
      environment: {
        CONTRIBUTIONS_BUCKET: bucket.bucketName,
        ALLOWED_ORIGIN: props.webOrigins[0] ?? "*",
        UPLOAD_EXPIRY_S: "900",
      },
    });
    bucket.grantPut(fn, "contributions/*");

    const api = new RestApi(this, "ContributionsApi", {
      restApiName: "bongolese-contributions",
      description: "Bongolese sample contributions",
      endpointConfiguration: { types: [EndpointType.REGIONAL] },
      deployOptions: {
        stageName: "v0",
        throttlingRateLimit: props.rateLimit,
        throttlingBurstLimit: props.burstLimit,
        loggingLevel: MethodLoggingLevel.OFF,
        metricsEnabled: true,
      },
      defaultCorsPreflightOptions: {
        allowOrigins: props.webOrigins,
        allowMethods: ["GET", "POST", "OPTIONS"],
        allowHeaders: ["Content-Type"],
        maxAge: Duration.hours(1),
      },
      cloudWatchRole: false,
    });
    const integration = new LambdaIntegration(fn, { proxy: true });
    const contributions = api.root.addResource("contributions");
    contributions.addMethod("POST", integration);
    contributions.addResource("instruments").addMethod("GET", integration);

    const topic = new Topic(this, "ContributionsTopic", {
      topicName: "bongolese-contributions",
      displayName: "Bongolese",
    });
    topic.addSubscription(new EmailSubscription(props.notifyEmail));

    new Rule(this, "SampleUploadedRule", {
      ruleName: "bongolese-sample-uploaded",
      description: "Email the maintainer when a contributed sample lands in the bucket",
      eventPattern: {
        source: ["aws.s3"],
        detailType: ["Object Created"],
        detail: {
          bucket: { name: [bucket.bucketName] },
          object: { key: AUDIO_SUFFIXES.map((suffix) => ({ suffix })) },
        },
      },
      targets: [
        new SnsTopic(topic, {
          message: RuleTargetInput.fromText(
            [
              "A new sample was contributed to Bongolese.",
              "",
              `File: s3://${EventField.fromPath("$.detail.bucket.name")}/${EventField.fromPath("$.detail.object.key")}`,
              `Size: ${EventField.fromPath("$.detail.object.size")} bytes`,
              `Received: ${EventField.fromPath("$.time")}`,
              `Details (instrument, stroke, contributor, CC0 consent): the same key with .json appended.`,
            ].join("\n"),
          ),
        }),
      ],
    });

    new CfnOutput(this, "ContributionsBaseUrl", {
      value: api.url.replace(/\/$/, ""),
      description: "Set as VITE_CONTRIBUTIONS_BASE_URL when building the web app",
    });
    new CfnOutput(this, "ContributionsBucketName", { value: bucket.bucketName });
  }
}
