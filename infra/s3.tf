resource "aws_s3_bucket" "site" {
  bucket = local.site_bucket_name
  tags   = local.common_tags
}

resource "aws_s3_bucket_public_access_block" "site" {
  bucket = aws_s3_bucket.site.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "site" {
  bucket = aws_s3_bucket.site.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket" "docs" {
  bucket = local.docs_bucket_name
  tags = merge(local.common_tags, {
    Purpose = "chatbot-rag-documents"
    Phase   = "2-reserved"
  })
}

resource "aws_s3_bucket_public_access_block" "docs" {
  bucket = aws_s3_bucket.docs.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "docs" {
  bucket = aws_s3_bucket.docs.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "docs" {
  bucket = aws_s3_bucket.docs.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket" "docs_us_east_1" {
  provider = aws.us_east_1

  bucket = "${var.project}-docs-us-east-1"

  tags = local.common_tags
}

resource "aws_s3_bucket_versioning" "docs_us_east_1" {
  provider = aws.us_east_1

  bucket = aws_s3_bucket.docs_us_east_1.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "docs_us_east_1" {
  provider = aws.us_east_1

  bucket = aws_s3_bucket.docs_us_east_1.id

  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}