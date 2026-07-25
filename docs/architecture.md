# AI Portfolio Platform Architecture

User

↓

CloudFront

↓

Amazon S3

↓

API Gateway

↓

AWS Lambda

↓

Amazon Bedrock

↓

Amazon Nova Micro

## Infrastructure

Infrastructure is provisioned entirely using Terraform.

Remote Terraform state is stored securely in Amazon S3.

## Security

- IAM Least Privilege
- API Gateway Throttling
- CloudWatch Monitoring
- SNS Alerts

## Future Roadmap

- Retrieval-Augmented Generation (RAG)
- Better document retrieval
- GitHub Actions CI/CD
- CloudWatch Dashboard
- Bedrock Knowledge Bases