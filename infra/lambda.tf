

resource "aws_lambda_function" "chatbot" {
  function_name = local.lambda_name

  filename         = "${path.module}/lambda/chatbot.zip"
  source_code_hash = filebase64sha256("${path.module}/lambda/chatbot.zip")

  role    = aws_iam_role.lambda_exec.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 512
  timeout     = 30

  tags = local.common_tags
}