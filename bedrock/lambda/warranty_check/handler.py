"""
Lambda handler for Fleet Health Triage Agent — warranty_check Action Group.
Invoked by AWS Bedrock AgentCore when the agent calls the check_warranty function.
"""
import json

WARRANTY = {
    "LUC-001": {"vehicleId": "LUC-001", "underWarranty": True,  "warrantyExpiry": "2027-03-15", "warrantyType": "Comprehensive", "remainingMonths": 8},
    "LUC-002": {"vehicleId": "LUC-002", "underWarranty": True,  "warrantyExpiry": "2026-08-20", "warrantyType": "Comprehensive", "remainingMonths": 1},
    "LUC-003": {"vehicleId": "LUC-003", "underWarranty": True,  "warrantyExpiry": "2027-01-10", "warrantyType": "Comprehensive", "remainingMonths": 6},
    "LUC-004": {"vehicleId": "LUC-004", "underWarranty": True,  "warrantyExpiry": "2028-06-30", "warrantyType": "Comprehensive", "remainingMonths": 24},
    "LUC-005": {"vehicleId": "LUC-005", "underWarranty": True,  "warrantyExpiry": "2028-09-15", "warrantyType": "Comprehensive", "remainingMonths": 27},
    "LUC-006": {"vehicleId": "LUC-006", "underWarranty": True,  "warrantyExpiry": "2028-11-30", "warrantyType": "Comprehensive", "remainingMonths": 29},
    "LUC-007": {"vehicleId": "LUC-007", "underWarranty": False, "warrantyExpiry": "2025-03-15", "warrantyType": "Expired",       "remainingMonths": 0},
    "LUC-008": {"vehicleId": "LUC-008", "underWarranty": False, "warrantyExpiry": "2023-01-10", "warrantyType": "Expired",       "remainingMonths": 0},
}


def handler(event, context):
    vehicle_id = _get_param(event, "vehicle_id").upper()
    warranty   = WARRANTY.get(vehicle_id)

    if warranty:
        result = {"found": True, **warranty}
    else:
        result = {"found": False, "vehicleId": vehicle_id, "message": f"No warranty record for {vehicle_id}"}

    return _response(event, json.dumps(result))


def _get_param(event: dict, name: str) -> str:
    for p in event.get("parameters", []):
        if p["name"] == name:
            return p["value"]
    return ""


def _response(event: dict, body: str) -> dict:
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup":      event.get("actionGroup", "FleetTools"),
            "function":         event.get("function",    "check_warranty"),
            "functionResponse": {
                "responseBody": {
                    "TEXT": {"body": body}
                }
            }
        }
    }
