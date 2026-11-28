# AWS AI Portfolio Assistant — Infrastructure & Backend

Serverless AWS infrastructure and Python backend for **[ghanashyamr.com](https://ghanashyamr.com)**, a personal portfolio with a RAG chatbot that answers recruiter questions using only my own documents.

- **Frontend repo:** [ghanashyamawsportfolio-frontend](https://github.com/ghanashyam-r/ghanashyamawsportfolio-frontend) (Next.js 16, TypeScript, static export)
- **This repo:** Terraform for AWS, the Lambda chatbot backend, and the knowledge-base documents

## Architecture

```mermaid
flowchart LR
    U[Visitor's browser] -->|HTTPS| CF[CloudFront<br/>ghanashyamr.com]
    CF -->|/* static files| S3[(S3 site bucket<br/>private, OAC)]
    CF -->|/api/*| API[API Gateway<br/>HTTP API]
    API --> L[Lambda<br/>Python 3.13]
    L -->|Retrieve top 5 chunks| KB[(Bedrock Knowledge Base<br/>us-east-1)]
    L -->|Converse API| NM[Amazon Nova Micro]
    L -->|rate limits, chat logs,<br/>daily visitors| DDB[(DynamoDB)]
    L -.->|logs| CW[CloudWatch]
    CW -.->|alarms| SNS[SNS email]
```

**How a chat request works**
1. The browser sends `POST /api/chat` to the same domain. CloudFront routes `/api/*` to API Gateway (no caching).
2. API Gateway (throttled to 5 req/s, burst 10) invokes the Lambda.
3. The Lambda validates the message and records a daily unique visitor. Pure greetings get an instant reply with no AI call.
4. It checks the visitor's hourly limit (20 messages) with one atomic DynamoDB update.
5. It retrieves the 5 most relevant chunks from a Bedrock Knowledge Base built from [`docs/`](docs/).
6. It sends them, with strict grounding rules, to Amazon Nova Micro through the Bedrock Converse API (temperature 0.3).
7. The answer is cleaned, logged to DynamoDB with its outcome and retrieval scores, and returned as JSON.

| Layer | Service | Key settings |
|---|---|---|
| CDN / TLS | CloudFront + ACM | Custom domain, OAC to S3, CloudFront Function for clean URLs, real 404 page |
| Static site | S3 | Private, Block Public Access, versioning |
| API | API Gateway HTTP API | `POST /api/chat`, Lambda proxy (payload v2.0), throttling |
| Compute | Lambda | Python 3.13, 512 MB, 30 s, ap-south-1 |
| Retrieval | Bedrock Knowledge Base | us-east-1, top-5 chunks, docs in S3 |
| Generation | Bedrock Converse API | `apac.amazon.nova-micro-v1:0` (cross-region inference profile) |
| Data | DynamoDB | One on-demand table: per-visitor rate limits, chat logs, daily unique visitors; TTL expiry |
| Monitoring | CloudWatch + SNS | Bedrock-call metric with a >200/hour alarm; billing alarms at $1 / $5 / $10 |
| IaC | Terraform | S3 remote state with native locking; providers for ap-south-1 and us-east-1. The Knowledge Base itself is created in the console, since the Terraform AWS provider doesn't support the managed type yet; its ID is passed in as a variable |
| DNS | Cloudflare | DNS only (no proxy) |

## Repository structure

```
.
├── docs/                      # Knowledge Base source documents (uploaded to S3)
└── infra/
    ├── main.tf                # Terraform/providers/S3 backend
    ├── variables.tf, locals.tf, outputs.tf
    ├── s3.tf                  # Site bucket + Knowledge Base docs bucket
    ├── cloudfront.tf          # Distribution, OAC, URL-rewrite function
    ├── acm.tf                 # Certificate (us-east-1) + validation
    ├── apigateway.tf          # HTTP API, route, stage, permission
    ├── lambda.tf, iam.tf      # Function + execution role
    ├── dynamodb.tf            # Chat table (rate limits, logs, visitors)
    ├── monitoring.tf          # Metric filter, usage alarm, SNS
    ├── billing.tf             # Billing alarms (us-east-1)
    └── lambda/
        ├── lambda_function.py # Handler: parse, validate, greet, retrieve, generate
        ├── knowledge_base.py  # Bedrock Knowledge Base Retrieve
        ├── bedrock_service.py # Converse API call
        ├── storage.py         # DynamoDB rate limit, visitor count, chat log
        ├── prompts.py         # System prompt (identity, grounding, style)
        ├── prompt_builder.py  # User prompt with retrieved context
        ├── formatter.py       # Markdown cleanup, keeps URLs visible
        ├── validation.py      # Type and length checks
        ├── config.py          # Model ID, limits, Knowledge Base ID
        ├── build.sh           # Builds chatbot.zip
        └── requirements.txt   # Pinned boto3/botocore
```

## API

`POST /api/chat`

```json
{ "message": "What AWS projects has he built?" }
```

| Status | Body | When |
|---|---|---|
| 200 | `{"response": "..."}` | Answer, greeting, or "not found in the portfolio" |
| 400 | `{"error": "..."}` | Invalid JSON, non-text message, empty, or over 1,000 characters |
| 429 | `{"error": "..."}` | Visitor sent more than 20 messages in the current hour |
| 500 | `{"error": "Unable to process the request at this time."}` | Unexpected server error (details only in CloudWatch) |

## Security
- Private S3 buckets; CloudFront is the only reader (OAC + `AWS:SourceArn` condition).
- HTTPS everywhere, TLS 1.2+.
- API throttling, per-visitor rate limiting and input validation.
- A dedicated Lambda role limited to logs, Bedrock and writes to its own DynamoDB table, with no ability to change IAM permissions.
- Generic error messages to clients; CloudWatch logs record measurements (scores, sources, tokens, latency), not visitor text.
- Questions and answers are kept in DynamoDB for 60 days to improve the docs, with no visitor identifier attached. Visitor IPs are never stored: only a keyed hash that changes daily, used for rate limits and unique-visitor counts.
- DynamoDB failures never block a reply: the rate limit fails open and logging is best-effort.
- No secrets in the repository: `terraform.tfvars`, state files and build output are gitignored.

## Cost
Close to zero at portfolio traffic: serverless services, free tiers and the cheapest suitable model. The only fixed cost is the domain (about $11/year). Billing alarms email at $1, $5 and $10.

## Roadmap
- A tool-using agent loop on the Bedrock Converse API
- A portfolio MCP server
- GitHub Actions CI/CD with OIDC
