# Architecture of Ghanashyam's AI Portfolio Platform

## Overview of Ghanashyam's portfolio platform architecture
Ghanashyam's AI portfolio platform at https://ghanashyamr.com is a serverless AWS application. It has two parts: a static website, and a RAG chatbot that answers questions about Ghanashyam from his own documents. Ghanashyam built it alone. He defined its AWS infrastructure in Terraform, except the Bedrock Knowledge Base, which he set up in the AWS console; the DNS records are managed in Cloudflare. Everything below is built and live unless it is listed under "Planned".

## Request flow in Ghanashyam's portfolio chatbot
1. A visitor's browser loads https://ghanashyamr.com from Amazon CloudFront.
2. The chat sends POST /api/chat to the same domain.
3. CloudFront routes /api/* to an Amazon API Gateway HTTP API.
4. API Gateway invokes a Python 3.13 AWS Lambda function in ap-south-1 (Mumbai).
5. The Lambda validates the message. Greetings get an instant reply with no model call.
6. For other questions, the Lambda retrieves the 5 most relevant chunks from an Amazon Bedrock Knowledge Base in us-east-1.
7. The Lambda sends those chunks, with strict grounding rules, to Amazon Nova Micro through the Bedrock Converse API.
8. The answer goes back to the browser.

## Frontend and hosting of Ghanashyam's portfolio
- **Site:** Next.js 16 with TypeScript, built as a static export.
- **Storage and delivery:** the files sit in a private Amazon S3 bucket and are served only through CloudFront, using Origin Access Control.
- **HTTPS:** a free AWS Certificate Manager certificate (DNS-validated) with TLS 1.2 or higher.
- **Domain and DNS:** the domain was bought from Cloudflare Registrar. DNS is on Cloudflare in DNS-only mode, with no Cloudflare proxy.
- **Clean URLs:** a CloudFront Function maps clean URLs such as /chat to the static export's HTML files. Missing pages return a real 404 page.

## Backend of Ghanashyam's portfolio chatbot
- **API:** Amazon API Gateway HTTP API, throttled to 5 requests per second with a burst of 10.
- **Compute:** AWS Lambda, Python 3.13, 512 MB memory, 30-second timeout, in ap-south-1.
- **Input validation:** messages are limited to 1,000 characters.
- **Retrieval:** the 5 most relevant chunks from an Amazon Bedrock Knowledge Base in us-east-1.
- **Generation:** Amazon Nova Micro through the Bedrock Converse API, at temperature 0.3, using a cross-region APAC inference profile.
- **Grounding:** the model is told to answer only from the retrieved chunks, and to say it couldn't find the answer otherwise.

## How Ghanashyam's RAG design evolved
Ghanashyam built retrieval in three stages:
1. **No retrieval:** the model answered without any of Ghanashyam's documents.
2. **Full context:** every document was loaded from S3 into each prompt.
3. **Managed vector search:** a Bedrock Knowledge Base chunks and embeds the documents and returns only the 5 most relevant chunks per question.

Ghanashyam keeps retrieval (the Knowledge Base) separate from generation (the Converse API). This gives him control over the prompt, the model choice and the fallback behaviour, and lets him debug each step on its own.

## Infrastructure as Code in Ghanashyam's portfolio
Ghanashyam defined the platform's AWS infrastructure in Terraform:
- Remote state in Amazon S3, with native S3 state locking.
- Two AWS provider configurations: ap-south-1 for the main infrastructure, and us-east-1 for the Knowledge Base's document bucket, the ACM certificate and the billing alarms.
- Consistent resource naming and tagging.

A few parts sit outside Terraform: the Bedrock Knowledge Base and the Terraform state bucket were created in the AWS console, and the DNS records live in Cloudflare.

## Monitoring and cost control in Ghanashyam's portfolio
- **Logs and metrics:** CloudWatch logs, plus a custom metric that counts Bedrock calls. An alarm fires above 200 calls per hour.
- **Billing alarms:** at $1, $5 and $10.
- **Alerts:** sent by email through Amazon SNS.
- **What logs record:** measurements only (relevance scores, source file names, token counts and latency), not visitor message content.
- **Cost:** close to zero at portfolio traffic, because the platform is serverless, uses free tiers and runs the cheapest suitable model. The domain costs about $11 per year.

## Security in Ghanashyam's portfolio
- Private S3 buckets
- HTTPS everywhere
- API throttling
- Input validation (1,000-character limit)
- A dedicated Lambda role limited to writing logs and calling Bedrock, with no ability to change IAM permissions
- No secrets in code

## Problems Ghanashyam solved while building the portfolio
- **Wrong S3 bucket:** a document was uploaded to a development bucket, not the bucket the Knowledge Base actually reads from, so it was never retrieved. Ghanashyam traced the Knowledge Base data source, moved the file, re-synced and retested.
- **Cross-region SDK client:** the Lambda runs in ap-south-1 but the Knowledge Base is in us-east-1, so the Bedrock Agent Runtime client has to target us-east-1 explicitly.
- **SDK compatibility:** a Bedrock request configuration failed with the installed SDK. Ghanashyam split retrieval from generation and pinned the boto3 and botocore versions.
- **Lambda packaging:** dependencies are installed into the deployment package, not the local Python environment. The ZIP must be built before Terraform applies.
- **Model identity:** the model once described itself as built by Amazon. Ghanashyam fixed this with explicit identity and no-false-claims rules in the system prompt.
- **Unnecessary model calls:** greetings went through the full RAG pipeline. Deterministic greeting handling now cuts cost and latency.

## Planned improvements to Ghanashyam's portfolio (not built yet)
These features are planned and are not live:
- Conversation logging in Amazon DynamoDB, to find unanswered questions
- Per-visitor rate limiting
- A tool-using agent loop on the Bedrock Converse API
- A portfolio MCP (Model Context Protocol) server
- CI/CD with GitHub Actions
- Tighter IAM permissions scoped to exact resources
