output "api_url" {
  value = aws_apigatewayv2_api.main.api_endpoint
}

output "ingest_url" {
  value = "${aws_apigatewayv2_api.main.api_endpoint}/measurements"
}

output "api_key" {
  value     = random_password.api_key.result
  sensitive = true
}

output "queue_url" {
  value = aws_sqs_queue.main.url
}

output "dlq_url" {
  value = aws_sqs_queue.dlq.url
}
