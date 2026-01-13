# Outputs for Terraform configuration

output "s3_bucket_name" {
  description = "Name of the S3 bucket for product data"
  value       = aws_s3_bucket.product_data.bucket
}

output "s3_bucket_arn" {
  description = "ARN of the S3 bucket for product data"
  value       = aws_s3_bucket.product_data.arn
}

output "rds_instance_endpoint" {
  description = "RDS MySQL instance endpoint"
  value       = aws_db_instance.mysql.endpoint
  sensitive   = true
}

output "rds_instance_port" {
  description = "RDS MySQL instance port"
  value       = aws_db_instance.mysql.port
}

output "rds_instance_id" {
  description = "RDS MySQL instance ID"
  value       = aws_db_instance.mysql.id
}

output "rds_instance_arn" {
  description = "RDS MySQL instance ARN"
  value       = aws_db_instance.mysql.arn
}

output "db_secret_name" {
  description = "Name of the Secrets Manager secret for database credentials"
  value       = aws_secretsmanager_secret.db_credentials.name
}

output "db_secret_arn" {
  description = "ARN of the Secrets Manager secret for database credentials"
  value       = aws_secretsmanager_secret.db_credentials.arn
}

output "lambda_function_name" {
  description = "Name of the Lambda function"
  value       = aws_lambda_function.search_products.function_name
}

output "lambda_function_arn" {
  description = "ARN of the Lambda function"
  value       = aws_lambda_function.search_products.arn
}

output "lambda_function_invoke_arn" {
  description = "Invoke ARN of the Lambda function"
  value       = aws_lambda_function.search_products.invoke_arn
}

output "api_gateway_url" {
  description = "URL of the API Gateway endpoint"
  value       = "${aws_api_gateway_deployment.search_api.invoke_url}search"
}

output "api_gateway_rest_api_id" {
  description = "ID of the API Gateway REST API"
  value       = aws_api_gateway_rest_api.search_api.id
}

output "api_gateway_stage_name" {
  description = "Name of the API Gateway stage"
  value       = aws_api_gateway_stage.prod.stage_name
}

output "lambda_role_arn" {
  description = "ARN of the Lambda execution role"
  value       = aws_iam_role.lambda.arn
}

output "mysql_security_group_id" {
  description = "ID of the MySQL security group"
  value       = aws_security_group.mysql.id
}

output "lambda_security_group_id" {
  description = "ID of the Lambda security group"
  value       = aws_security_group.lambda.id
}

output "db_subnet_group_name" {
  description = "Name of the DB subnet group"
  value       = aws_db_subnet_group.mysql.name
}
