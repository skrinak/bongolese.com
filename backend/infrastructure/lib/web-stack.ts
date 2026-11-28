import { CfnOutput, RemovalPolicy, Stack, Tags, type StackProps } from "aws-cdk-lib";
import { Certificate, CertificateValidation } from "aws-cdk-lib/aws-certificatemanager";
import {
  AllowedMethods,
  CachePolicy,
  Distribution,
  Function as CloudFrontFunction,
  FunctionCode,
  FunctionEventType,
  FunctionRuntime,
  HttpVersion,
  PriceClass,
  ResponseHeadersPolicy,
  SecurityPolicyProtocol,
  ViewerProtocolPolicy,
} from "aws-cdk-lib/aws-cloudfront";
import { S3BucketOrigin } from "aws-cdk-lib/aws-cloudfront-origins";
import { AaaaRecord, ARecord, HostedZone, RecordTarget } from "aws-cdk-lib/aws-route53";
import { CloudFrontTarget } from "aws-cdk-lib/aws-route53-targets";
import { BlockPublicAccess, Bucket, BucketEncryption, ObjectOwnership } from "aws-cdk-lib/aws-s3";
import type { Construct } from "constructs";

export interface WebStackProps extends StackProps {
  domainName: string;
  hostedZoneId: string;
}

const WWW_REDIRECT = `function handler(event) {
  var request = event.request;
  var host = request.headers.host ? request.headers.host.value : "";
  if (host.indexOf("www.") !== 0) return request;
  var query = Object.keys(request.querystring).map(function (k) {
    var v = request.querystring[k];
    return v.value ? encodeURIComponent(k) + "=" + encodeURIComponent(v.value) : encodeURIComponent(k);
  }).join("&");
  return {
    statusCode: 301,
    statusDescription: "Moved Permanently",
    headers: { location: { value: "https://" + host.substring(4) + request.uri + (query ? "?" + query : "") } },
  };
}`;

export class WebStack extends Stack {
  constructor(scope: Construct, id: string, props: WebStackProps) {
    super(scope, id, props);
    Tags.of(this).add("project", "bongolese");

    const www = `www.${props.domainName}`;
    const zone = HostedZone.fromHostedZoneAttributes(this, "Zone", { hostedZoneId: props.hostedZoneId, zoneName: props.domainName });

    const bucket = new Bucket(this, "WebBucket", {
      bucketName: `bongolese-web-${this.account}`,
      blockPublicAccess: BlockPublicAccess.BLOCK_ALL,
      encryption: BucketEncryption.S3_MANAGED,
      enforceSSL: true,
      objectOwnership: ObjectOwnership.BUCKET_OWNER_ENFORCED,
      removalPolicy: RemovalPolicy.RETAIN,
    });

    const certificate = new Certificate(this, "WebCertificate", {
      domainName: props.domainName,
      subjectAlternativeNames: [www],
      validation: CertificateValidation.fromDns(zone),
    });

    const redirectWww = new CloudFrontFunction(this, "RedirectWww", {
      functionName: "bongolese-redirect-www",
      comment: "Redirect www.bongolese.com to the bare domain",
      runtime: FunctionRuntime.JS_2_0,
      code: FunctionCode.fromInline(WWW_REDIRECT),
    });

    const distribution = new Distribution(this, "WebDistribution", {
      comment: "Bongolese web app",
      domainNames: [props.domainName, www],
      certificate,
      defaultRootObject: "index.html",
      httpVersion: HttpVersion.HTTP2_AND_3,
      minimumProtocolVersion: SecurityPolicyProtocol.TLS_V1_2_2021,
      priceClass: PriceClass.PRICE_CLASS_100,
      defaultBehavior: {
        origin: S3BucketOrigin.withOriginAccessControl(bucket),
        viewerProtocolPolicy: ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
        allowedMethods: AllowedMethods.ALLOW_GET_HEAD_OPTIONS,
        cachePolicy: CachePolicy.CACHING_OPTIMIZED,
        responseHeadersPolicy: ResponseHeadersPolicy.SECURITY_HEADERS,
        compress: true,
        functionAssociations: [{ function: redirectWww, eventType: FunctionEventType.VIEWER_REQUEST }],
      },
    });

    const target = RecordTarget.fromAlias(new CloudFrontTarget(distribution));
    for (const [name, recordName] of [["Apex", props.domainName], ["Www", www]] as const) {
      new ARecord(this, `${name}A`, { zone, recordName, target });
      new AaaaRecord(this, `${name}Aaaa`, { zone, recordName, target });
    }

    new CfnOutput(this, "WebUrl", { value: `https://${props.domainName}/` });
    new CfnOutput(this, "WebBucketName", { value: bucket.bucketName });
    new CfnOutput(this, "WebDistributionId", { value: distribution.distributionId });
    new CfnOutput(this, "WebDistributionDomain", { value: distribution.distributionDomainName });
  }
}
