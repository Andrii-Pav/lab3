resource "random_password" "api_key" {
  length  = 32
  special = false
}

resource "aws_iam_role" "lambda" {
  name = "${var.project}-lambda"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "vpc_access" {
  role       = aws_iam_role.lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy" "lambda" {
  name = "${var.project}-lambda"
  role = aws_iam_role.lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["sqs:SendMessage", "sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
        Resource = aws_sqs_queue.main.arn
      },
      {
        Effect   = "Allow"
        Action   = ["dynamodb:PutItem", "dynamodb:Query"]
        Resource = aws_dynamodb_table.raw.arn
      }
    ]
  })
}

resource "aws_cloudwatch_log_group" "functions" {
  for_each          = toset(["ingest", "processor", "history"])
  name              = "/aws/lambda/${var.project}-${each.key}"
  retention_in_days = 7
}

locals {
  zip_path = "${path.module}/../dist/functions.zip"

  db_env = {
    DB_HOST     = aws_db_instance.main.address
    DB_NAME     = aws_db_instance.main.db_name
    DB_USER     = aws_db_instance.main.username
    DB_PASSWORD = random_password.db.result
  }
}

resource "aws_lambda_function" "ingest" {
  function_name    = "${var.project}-ingest"
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.13"
  handler          = "ingest.handler"
  filename         = local.zip_path
  source_code_hash = filebase64sha256(local.zip_path)

  environment {
    variables = {
      QUEUE_URL = aws_sqs_queue.main.url
      API_KEY   = random_password.api_key.result
    }
  }

  depends_on = [aws_cloudwatch_log_group.functions]
}

resource "aws_lambda_function" "processor" {
  function_name    = "${var.project}-processor"
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.13"
  handler          = "processor.handler"
  filename         = local.zip_path
  source_code_hash = filebase64sha256(local.zip_path)
  memory_size      = 256
  timeout          = 10

  vpc_config {
    subnet_ids         = aws_subnet.private[*].id
    security_group_ids = [aws_security_group.lambda.id]
  }

  environment {
    variables = merge(local.db_env, {
      DYNAMO_TABLE = aws_dynamodb_table.raw.name
    })
  }

  depends_on = [aws_cloudwatch_log_group.functions, aws_iam_role_policy_attachment.vpc_access]
}

resource "aws_lambda_function" "history" {
  function_name    = "${var.project}-history"
  role             = aws_iam_role.lambda.arn
  runtime          = "python3.13"
  handler          = "history.handler"
  filename         = local.zip_path
  source_code_hash = filebase64sha256(local.zip_path)
  memory_size      = 256
  timeout          = 10

  vpc_config {
    subnet_ids         = aws_subnet.private[*].id
    security_group_ids = [aws_security_group.lambda.id]
  }

  environment {
    variables = merge(local.db_env, {
      DYNAMO_TABLE = aws_dynamodb_table.raw.name
      API_KEY      = random_password.api_key.result
    })
  }

  depends_on = [aws_cloudwatch_log_group.functions, aws_iam_role_policy_attachment.vpc_access]
}

resource "aws_lambda_event_source_mapping" "processor" {
  event_source_arn        = aws_sqs_queue.main.arn
  function_name           = aws_lambda_function.processor.arn
  batch_size              = 10
  function_response_types = ["ReportBatchItemFailures"]

  scaling_config {
    maximum_concurrency = 2
  }

  depends_on = [aws_iam_role_policy.lambda]
}
