import os


def _int_env(name, default):
    # A missing or malformed value falls back to the default instead of
    # crashing the function at import time.
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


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

# DynamoDB chat table (logging, rate limiting, unique visitors).
# If TABLE_NAME is empty, all of these features are switched off and the
# chatbot works exactly as before.
TABLE_NAME = os.environ.get("TABLE_NAME", "")
RATE_LIMIT_PER_HOUR = _int_env("RATE_LIMIT_PER_HOUR", 20)
LOG_RETENTION_DAYS = _int_env("LOG_RETENTION_DAYS", 60)

# Secret used to hash visitor IPs. Without it, rate limiting and visitor
# counting are switched off (logging still works).
VISITOR_HASH_SECRET = os.environ.get("VISITOR_HASH_SECRET", "")

# The exact sentence the prompts tell the model to use when the portfolio
# has no answer (see prompts.py / prompt_builder.py).
NOT_FOUND_PHRASE = "I couldn't find that information in Ghanashyam's portfolio."
