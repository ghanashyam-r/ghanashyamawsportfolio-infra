resource "aws_cloudfront_origin_access_control" "site" {
  name                              = local.cloudfront_oac_name
  origin_access_control_origin_type = "s3"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

# Maps clean URLs such as /chat to the files the Next.js static export
# produces (/chat.html). Paths with a file extension pass through unchanged.
resource "aws_cloudfront_function" "rewrite_html" {
  name    = "${var.project}-rewrite-html-${var.env}"
  runtime = "cloudfront-js-2.0"
  comment = "Map clean URLs like /chat to /chat.html for the Next.js static export"
  publish = true

  code = <<-EOT
    function handler(event) {
      var request = event.request;
      var uri = request.uri;
      if (uri.length > 1 && uri.endsWith('/')) { uri = uri.slice(0, -1); }
      var last = uri.split('/').pop();
      if (uri !== '/' && last.indexOf('.') === -1) { request.uri = uri + '.html'; }
      else { request.uri = uri; }
      return request;
    }
  EOT
}

resource "aws_cloudfront_distribution" "site" {
  enabled             = true
  default_root_object = "index.html"
  aliases             = [var.domain_name, "www.${var.domain_name}"]
  origin {
    domain_name              = aws_s3_bucket.site.bucket_regional_domain_name
    origin_id                = "S3-${local.site_bucket_name}"
    origin_access_control_id = aws_cloudfront_origin_access_control.site.id
  }
  origin {
    domain_name = replace(
      aws_apigatewayv2_api.chat_api.api_endpoint,
      "https://",
      ""
    )

    origin_id = "ApiGateway"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }
  ordered_cache_behavior {
    path_pattern           = "/api/*"
    allowed_methods        = ["GET", "HEAD", "OPTIONS", "PUT", "PATCH", "POST", "DELETE"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "ApiGateway"
    viewer_protocol_policy = "redirect-to-https"

    # Never cache API responses; forward the visitor's IP (CloudFront-Viewer-Address)
    # so the Lambda can rate-limit per visitor.
    cache_policy_id          = data.aws_cloudfront_cache_policy.caching_disabled.id
    origin_request_policy_id = aws_cloudfront_origin_request_policy.api.id
  }
  default_cache_behavior {
    allowed_methods        = ["GET", "HEAD"]
    cached_methods         = ["GET", "HEAD"]
    target_origin_id       = "S3-${local.site_bucket_name}"
    viewer_protocol_policy = "redirect-to-https"

    forwarded_values {
      query_string = false
      cookies {
        forward = "none"
      }
    }

    min_ttl     = 0
    default_ttl = 3600
    max_ttl     = 86400

    function_association {
      event_type   = "viewer-request"
      function_arn = aws_cloudfront_function.rewrite_html.arn
    }
  }

  # Missing pages return the real 404 page with a real 404 status.
  # (A private S3 bucket answers 403 for a missing object.)
  custom_error_response {
    error_code         = 403
    response_code      = 404
    response_page_path = "/404.html"
  }

  custom_error_response {
    error_code         = 404
    response_code      = 404
    response_page_path = "/404.html"
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate_validation.site.certificate_arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }

  tags = local.common_tags
}

resource "aws_s3_bucket_policy" "site" {
  bucket = aws_s3_bucket.site.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid    = "AllowCloudFrontOAC"
      Effect = "Allow"
      Principal = {
        Service = "cloudfront.amazonaws.com"
      }
      Action   = "s3:GetObject"
      Resource = "${aws_s3_bucket.site.arn}/*"
      Condition = {
        StringEquals = {
          "AWS:SourceArn" = aws_cloudfront_distribution.site.arn
        }
      }
    }]
  })
}
# AWS-managed policy: no caching (TTL 0) for the /api/* behaviour.
data "aws_cloudfront_cache_policy" "caching_disabled" {
  name = "Managed-CachingDisabled"
}

# What CloudFront forwards to API Gateway on /api/*.
# CloudFront-Viewer-Address is set by CloudFront itself (visitors can't fake it)
# and carries the visitor's IP for per-visitor rate limiting.
resource "aws_cloudfront_origin_request_policy" "api" {
  name    = "${var.project}-api-${var.env}"
  comment = "Forward viewer IP and content headers to the chat API"

  cookies_config {
    cookie_behavior = "none"
  }

  headers_config {
    header_behavior = "whitelist"
    headers {
      items = ["CloudFront-Viewer-Address", "Content-Type"]
    }
  }

  query_strings_config {
    query_string_behavior = "all"
  }
}
