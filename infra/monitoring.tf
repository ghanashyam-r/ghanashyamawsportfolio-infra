# Phase 2 — CloudWatch monitoring goes here
# Lambda error alarms
# API Gateway latency alarms
# Custom dashboard
resource "aws_sns_topic" "monitoring_alerts" {
  name = "${var.project}-monitoring-alerts"

  tags = local.common_tags
}
resource "aws_sns_topic_subscription" "monitoring_email" {
  topic_arn = aws_sns_topic.monitoring_alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

resource "aws_cloudwatch_log_metric_filter" "bedrock_invocations" {
  name           = "BedrockInvocations"
  log_group_name = "/aws/lambda/${local.lambda_name}"

  pattern = "\"Invoking Bedrock\""

  metric_transformation {
    name      = "BedrockInvocations"
    namespace = "PortfolioAI"
    value     = "1"
  }
}

resource "aws_cloudwatch_metric_alarm" "bedrock_usage_alarm" {
  alarm_name        = "${var.project}-bedrock-usage"
  alarm_description = "High Bedrock usage detected"

  namespace   = "PortfolioAI"
  metric_name = "BedrockInvocations"
  statistic   = "Sum"

  period              = 3600
  evaluation_periods  = 1
  threshold           = 200
  comparison_operator = "GreaterThanThreshold"

  alarm_actions = [
    aws_sns_topic.monitoring_alerts.arn
  ]

  treat_missing_data = "notBreaching"
}