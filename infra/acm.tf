# TLS certificate for the custom domain.
# CloudFront only accepts ACM certificates from us-east-1.
# Validation is by DNS: copy the records from the
# "acm_validation_records" output into Cloudflare (DNS only / grey cloud).
resource "aws_acm_certificate" "site" {
  provider = aws.us_east_1

  domain_name               = var.domain_name
  subject_alternative_names = ["www.${var.domain_name}"]
  validation_method         = "DNS"

  tags = local.common_tags

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_acm_certificate_validation" "site" {
  provider        = aws.us_east_1
  certificate_arn = aws_acm_certificate.site.arn
}