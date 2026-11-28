import { fileURLToPath } from "node:url";
import { CfnOutput, Duration, RemovalPolicy, Stack, Tags, type StackProps } from "aws-cdk-lib";
import { EndpointType, LambdaIntegration, MethodLoggingLevel, RestApi } from "aws-cdk-lib/aws-apigateway";
import { Platform } from "aws-cdk-lib/aws-ecr-assets";
import { Architecture, DockerImageCode, DockerImageFunction } from "aws-cdk-lib/aws-lambda";
import { LogGroup, RetentionDays } from "aws-cdk-lib/aws-logs";
import type { Construct } from "constructs";

export interface G2pStackProps extends StackProps {
  webOrigin: string;
  rateLimit: number;
  burstLimit: number;
}

export class G2pStack extends Stack {
  constructor(scope: Construct, id: string, props: G2pStackProps) {
    super(scope, id, props);
    Tags.of(this).add("project", "bongolese");

    const handlerDir = fileURLToPath(new URL("../../lambda/g2p", import.meta.url));

    const logGroup = new LogGroup(this, "G2pLogs", {
      logGroupName: "/aws/lambda/bongolese-g2p",
      retention: RetentionDays.ONE_MONTH,
      removalPolicy: RemovalPolicy.DESTROY,
    });

    const fn = new DockerImageFunction(this, "G2pFunction", {
      functionName: "bongolese-g2p",
      description: "Text to IPA for Bongolese (eSpeak NG + Epitran), deterministic",
      code: DockerImageCode.fromImageAsset(handlerDir, { platform: Platform.LINUX_ARM64 }),
      architecture: Architecture.ARM_64,
      memorySize: 1024,
      timeout: Duration.seconds(20),
      logGroup,
      environment: { G2P_ALLOWED_ORIGIN: props.webOrigin },
    });

    const api = new RestApi(this, "G2pApi", {
      restApiName: "bongolese-g2p",
      description: "Bongolese text-to-IPA API (specs/api/openapi/g2p.v0.yaml)",
      endpointConfiguration: { types: [EndpointType.REGIONAL] },
      deployOptions: {
        stageName: "v0",
        throttlingRateLimit: props.rateLimit,
        throttlingBurstLimit: props.burstLimit,
        loggingLevel: MethodLoggingLevel.OFF,
        metricsEnabled: true,
      },
      defaultCorsPreflightOptions: {
        allowOrigins: [props.webOrigin],
        allowMethods: ["GET", "POST", "OPTIONS"],
        allowHeaders: ["Content-Type"],
        maxAge: Duration.hours(1),
      },
      cloudWatchRole: false,
    });

    const integration = new LambdaIntegration(fn, { proxy: true });
    const g2p = api.root.addResource("g2p");
    g2p.addMethod("POST", integration);
    g2p.addResource("languages").addMethod("GET", integration);

    new CfnOutput(this, "G2pBaseUrl", {
      value: api.url.replace(/\/$/, ""),
      description: "Set as VITE_G2P_BASE_URL when building the web app",
    });
  }
}
