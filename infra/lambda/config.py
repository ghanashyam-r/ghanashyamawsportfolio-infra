import os

# Set by Terraform (var.bedrock_model_id). The default keeps the function
# working even if the environment variable is missing.
MODEL_ID = os.environ.get("MODEL_ID", "apac.amazon.nova-micro-v1:0")

MAX_RESPONSE_TOKENS = 800
TEMPERATURE = 0.3
MAX_PROMPT_LENGTH = 1000
CONTENT_TYPE = "application/json"

# Set by Terraform (var.knowledge_base_id). The default keeps the function
# working even if the environment variable is missing.
KNOWLEDGE_BASE_ID = os.environ.get("KNOWLEDGE_BASE_ID", "ZKEB5K3SKB")


