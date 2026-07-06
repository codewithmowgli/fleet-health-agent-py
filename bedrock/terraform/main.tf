terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.40.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = ">= 2.4.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

locals {
  prefix = "${var.agent_name}-${var.environment}"
}

# ═══════════════════════════════════════════════════════════════
# IAM — Role for Bedrock Agent
# ═══════════════════════════════════════════════════════════════

resource "aws_iam_role" "bedrock_agent_role" {
  name = "${local.prefix}-bedrock-agent-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid    = "BedrockAgentAssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "bedrock.amazonaws.com"
      }
      Action = "sts:AssumeRole"
      Condition = {
        StringEquals = {
          "aws:SourceAccount" = data.aws_caller_identity.current.account_id
        }
      }
    }]
  })
}

resource "aws_iam_role_policy" "bedrock_agent_policy" {
  name = "${local.prefix}-bedrock-agent-policy"
  role = aws_iam_role.bedrock_agent_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "InvokeFoundationModel"
        Effect = "Allow"
        Action = [
          "bedrock:InvokeModel",
          "bedrock:InvokeModelWithResponseStream"
        ]
        Resource = "arn:aws:bedrock:${var.aws_region}::foundation-model/${var.foundation_model}"
      },
      {
        Sid    = "InvokeLambdaTools"
        Effect = "Allow"
        Action = ["lambda:InvokeFunction"]
        Resource = [
          aws_lambda_function.vehicle_lookup.arn,
          aws_lambda_function.warranty_check.arn,
          aws_lambda_function.service_history.arn,
        ]
      }
    ]
  })
}

# ═══════════════════════════════════════════════════════════════
# IAM — Role for Lambda functions
# ═══════════════════════════════════════════════════════════════

resource "aws_iam_role" "lambda_role" {
  name = "${local.prefix}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# ═══════════════════════════════════════════════════════════════
# Lambda — Package & Deploy each tool
# ═══════════════════════════════════════════════════════════════

data "archive_file" "vehicle_lookup_zip" {
  type        = "zip"
  source_file = "${path.module}/../lambda/vehicle_lookup/handler.py"
  output_path = "${path.module}/dist/vehicle_lookup.zip"
}

data "archive_file" "warranty_check_zip" {
  type        = "zip"
  source_file = "${path.module}/../lambda/warranty_check/handler.py"
  output_path = "${path.module}/dist/warranty_check.zip"
}

data "archive_file" "service_history_zip" {
  type        = "zip"
  source_file = "${path.module}/../lambda/service_history/handler.py"
  output_path = "${path.module}/dist/service_history.zip"
}

resource "aws_lambda_function" "vehicle_lookup" {
  function_name    = "${local.prefix}-vehicle-lookup"
  role             = aws_iam_role.lambda_role.arn
  runtime          = var.lambda_runtime
  handler          = "handler.handler"
  filename         = data.archive_file.vehicle_lookup_zip.output_path
  source_code_hash = data.archive_file.vehicle_lookup_zip.output_base64sha256
  timeout          = var.lambda_timeout

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

resource "aws_lambda_function" "warranty_check" {
  function_name    = "${local.prefix}-warranty-check"
  role             = aws_iam_role.lambda_role.arn
  runtime          = var.lambda_runtime
  handler          = "handler.handler"
  filename         = data.archive_file.warranty_check_zip.output_path
  source_code_hash = data.archive_file.warranty_check_zip.output_base64sha256
  timeout          = var.lambda_timeout

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

resource "aws_lambda_function" "service_history" {
  function_name    = "${local.prefix}-service-history"
  role             = aws_iam_role.lambda_role.arn
  runtime          = var.lambda_runtime
  handler          = "handler.handler"
  filename         = data.archive_file.service_history_zip.output_path
  source_code_hash = data.archive_file.service_history_zip.output_base64sha256
  timeout          = var.lambda_timeout

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

# Allow Bedrock to invoke each Lambda
resource "aws_lambda_permission" "vehicle_lookup_bedrock" {
  statement_id  = "AllowBedrockInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.vehicle_lookup.function_name
  principal     = "bedrock.amazonaws.com"
  source_arn    = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:agent/*"
}

resource "aws_lambda_permission" "warranty_check_bedrock" {
  statement_id  = "AllowBedrockInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.warranty_check.function_name
  principal     = "bedrock.amazonaws.com"
  source_arn    = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:agent/*"
}

resource "aws_lambda_permission" "service_history_bedrock" {
  statement_id  = "AllowBedrockInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.service_history.function_name
  principal     = "bedrock.amazonaws.com"
  source_arn    = "arn:aws:bedrock:${var.aws_region}:${data.aws_caller_identity.current.account_id}:agent/*"
}

# ═══════════════════════════════════════════════════════════════
# S3 — Store OpenAPI schema for action group
# ═══════════════════════════════════════════════════════════════

resource "aws_s3_bucket" "agent_schemas" {
  bucket        = "${local.prefix}-schemas-${data.aws_caller_identity.current.account_id}"
  force_destroy = true

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

resource "aws_s3_bucket_versioning" "agent_schemas" {
  bucket = aws_s3_bucket.agent_schemas.id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_object" "fleet_tools_schema" {
  bucket       = aws_s3_bucket.agent_schemas.id
  key          = "fleet_tools_schema.json"
  source       = "${path.module}/../schemas/fleet_tools_schema.json"
  content_type = "application/json"
  etag         = filemd5("${path.module}/../schemas/fleet_tools_schema.json")
}

# ═══════════════════════════════════════════════════════════════
# Bedrock AgentCore — Agent
# ═══════════════════════════════════════════════════════════════

resource "aws_bedrockagent_agent" "fleet_health_agent" {
  agent_name              = local.prefix
  agent_resource_role_arn = aws_iam_role.bedrock_agent_role.arn
  foundation_model        = var.foundation_model
  idle_session_ttl_in_seconds = 600

  instruction = <<-EOT
    You are an expert Fleet Health Triage Agent for Lucid Motors.

    Your job is to autonomously evaluate EV vehicle fault data and produce a structured triage decision.

    Follow this 5-step pipeline for every request:
    1. EXTRACT    — parse the vehicle_id, fault_codes, mileage, and symptoms from the input
    2. VEHICLE_LOOKUP   — call lookup_vehicle to get vehicle model, year, and owner details
    3. WARRANTY_CHECK   — call check_warranty to determine if the vehicle is under warranty
    4. SERVICE_HISTORY  — call get_service_history to check total services and recurring issues
    5. DECISION         — based on all data, output exactly one of:
       - REPAIR              : isolated fault, under warranty, reasonable mileage
       - REPLACE             : recurring issues, high mileage (>80,000 km), multiple failures
       - ESCALATE_TO_IMPORTER: safety-critical fault, unknown fault code, design defect suspected
       - SCHEDULE_INSPECTION : vague symptoms, intermittent faults, insufficient data

    Always respond with valid JSON in this format:
    {
      "vehicleId": "...",
      "decision": "REPAIR | REPLACE | ESCALATE_TO_IMPORTER | SCHEDULE_INSPECTION",
      "reasoning": "...",
      "recommendedActions": ["...", "..."]
    }

    Be deterministic. Do not guess. Use tool data to support every decision.
  EOT

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

# ═══════════════════════════════════════════════════════════════
# Bedrock AgentCore — Action Group (tools)
# ═══════════════════════════════════════════════════════════════

resource "aws_bedrockagent_agent_action_group" "fleet_tools" {
  agent_id          = aws_bedrockagent_agent.fleet_health_agent.id
  agent_version     = "DRAFT"
  action_group_name = "FleetTools"
  description       = "Tools for vehicle lookup, warranty check, and service history retrieval"

  action_group_executor {
    lambda = aws_lambda_function.vehicle_lookup.arn   # primary Lambda; routes by function name
  }

  api_schema {
    s3 {
      s3_bucket_name = aws_s3_bucket.agent_schemas.id
      s3_object_key  = aws_s3_object.fleet_tools_schema.key
    }
  }

  depends_on = [
    aws_lambda_function.vehicle_lookup,
    aws_lambda_function.warranty_check,
    aws_lambda_function.service_history,
    aws_s3_object.fleet_tools_schema,
  ]
}

# ═══════════════════════════════════════════════════════════════
# Bedrock AgentCore — Prepare & Alias (makes agent invokable)
# ═══════════════════════════════════════════════════════════════

resource "aws_bedrockagent_agent_alias" "fleet_health_agent_alias" {
  agent_id         = aws_bedrockagent_agent.fleet_health_agent.id
  agent_alias_name = var.environment

  tags = { Environment = var.environment, Project = "fleet-health-agent" }
}

# ═══════════════════════════════════════════════════════════════
# Data sources
# ═══════════════════════════════════════════════════════════════

data "aws_caller_identity" "current" {}
