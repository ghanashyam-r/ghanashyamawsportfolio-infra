# One table for chat logs, per-visitor rate limits and daily unique visitors.
# Items expire automatically through TTL on expires_at.
resource "aws_dynamodb_table" "chat" {
  name         = local.chat_table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "pk"
  range_key    = "sk"

  attribute {
    name = "pk"
    type = "S"
  }

  attribute {
    name = "sk"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }

  tags = local.common_tags
}
