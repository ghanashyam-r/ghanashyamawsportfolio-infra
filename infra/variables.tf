variable "aws_region" {
  description = "Primary AWS region"
  type        = string
  default     = "ap-south-1"
}

variable "env" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "project" {
  description = "Project name prefix for all resources"
  type        = string
  default     = "ghanashyamawsportfolio"
}

variable "alert_email" {
  description = "Email for billing alerts"
  type        = string
}

variable "bedrock_model_id" {
  description = "Bedrock model or inference profile ID the chatbot uses (passed to the Lambda as MODEL_ID)"
  type        = string
  default     = "apac.amazon.nova-micro-v1:0"
}

variable "knowledge_base_id" {
  description = "Bedrock Knowledge Base ID (created in the console; passed to the Lambda as KNOWLEDGE_BASE_ID)"
  type        = string
  default     = "ZKEB5K3SKB"
}

variable "rate_limit_per_hour" {
  description = "Chat messages each visitor can send per hour (greetings don't count)"
  type        = number
  default     = 20
}

variable "log_retention_days" {
  description = "Days to keep chat logs and daily visitor markers in DynamoDB"
  type        = number
  default     = 60
}

variable "visitor_hash_secret" {
  description = "Secret used to hash visitor IPs (set in terraform.tfvars; generate with: openssl rand -hex 32)"
  type        = string
  sensitive   = true

  validation {
    condition     = length(var.visitor_hash_secret) >= 32
    error_message = "visitor_hash_secret must be at least 32 characters."
  }
}

variable "domain_name" {
  description = "Custom domain for the portfolio (DNS hosted on Cloudflare)"
  type        = string
  default     = "ghanashyamr.com"
}