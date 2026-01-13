# Data sources and external resources

# Archive Lambda function code
data "archive_file" "lambda" {
  type        = "zip"
  source_file = "../lambda_handler.py"
  output_path = "${path.module}/lambda.zip"
  
  # Include dependencies in the zip file
  depends_on = [
    null_resource.lambda_dependencies
  ]
}

# Install Lambda dependencies
resource "null_resource" "lambda_dependencies" {
  provisioner "local-exec" {
    command = <<-EOT
      # Create temporary directory for dependencies
      mkdir -p ${path.module}/lambda_package
      
      # Copy Lambda handler
      cp ../lambda_handler.py ${path.module}/lambda_package/
      
      # Install dependencies
      pip install -r ../requirements.txt -t ${path.module}/lambda_package/
      
      # Create zip file
      cd ${path.module}/lambda_package
      zip -r ../lambda.zip .
      
      # Clean up
      cd ${path.module}
      rm -rf lambda_package
    EOT
    
    working_dir = path.module
  }
  
  triggers = {
    # Re-run when requirements.txt changes
    requirements_hash = filemd5("../requirements.txt")
    lambda_hash      = filemd5("../lambda_handler.py")
  }
}
