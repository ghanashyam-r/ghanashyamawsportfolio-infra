

resource "aws_lambda_function" "chatbot" {
  function_name = local.lambda_name

  filename         = "${path.module}/lambda/chatbot.zip"
  source_code_hash = filebase64sha256("${path.module}/lambda/chatbot.zip")

  role    = aws_iam_role.lambda_exec.arn
  handler = "lambda_function.lambda_handler"
  runtime = "python3.13"

  memory_size = 512
  timeout     = 30

  environment {
    variables = {
      MODEL_ID          = var.bedrock_model_id
      KNOWLEDGE_BASE_ID = var.knowledge_base_id
    }
  }

  tags = local.common_tags
}