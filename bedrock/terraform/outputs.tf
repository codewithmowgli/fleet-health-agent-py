output "agent_id" {
  description = "Bedrock AgentCore agent ID"
  value       = aws_bedrockagent_agent.fleet_health_agent.id
}

output "agent_alias_id" {
  description = "Bedrock AgentCore agent alias ID (use this to invoke)"
  value       = aws_bedrockagent_agent_alias.fleet_health_agent_alias.agent_alias_id
}

output "agent_arn" {
  description = "Bedrock AgentCore agent ARN"
  value       = aws_bedrockagent_agent.fleet_health_agent.agent_arn
}

output "vehicle_lookup_lambda_arn" {
  description = "Lambda ARN — vehicle lookup tool"
  value       = aws_lambda_function.vehicle_lookup.arn
}

output "warranty_check_lambda_arn" {
  description = "Lambda ARN — warranty check tool"
  value       = aws_lambda_function.warranty_check.arn
}

output "service_history_lambda_arn" {
  description = "Lambda ARN — service history tool"
  value       = aws_lambda_function.service_history.arn
}

output "schema_bucket" {
  description = "S3 bucket holding the OpenAPI schema"
  value       = aws_s3_bucket.agent_schemas.bucket
}

output "invoke_command" {
  description = "AWS CLI command to invoke the agent"
  value       = <<-EOT
    aws bedrock-agent-runtime invoke-agent \
      --agent-id ${aws_bedrockagent_agent.fleet_health_agent.id} \
      --agent-alias-id ${aws_bedrockagent_agent_alias.fleet_health_agent_alias.agent_alias_id} \
      --session-id test-session-001 \
      --input-text '{"vehicle_id":"LUC-007","fault_codes":["DRV-001","SUSP-042"],"mileage":45000,"reported_symptoms":"Drivetrain noise, loose suspension"}' \
      outfile.txt
  EOT
}
