"""
Lambda handler for Fleet Health Triage Agent — service_history Action Group.
Invoked by AWS Bedrock AgentCore when the agent calls the get_service_history function.
"""
import json

SERVICE_HISTORY = {
    "LUC-001": {"vehicleId": "LUC-001", "totalServices": 2,  "lastServiceDate": "2025-01-10", "recurringIssues": [],                              "recentFaultCodes": ["SENS-021"],              "mileageAtLastService": 12000},
    "LUC-002": {"vehicleId": "LUC-002", "totalServices": 5,  "lastServiceDate": "2024-11-05", "recurringIssues": ["Battery degradation"],          "recentFaultCodes": ["BATT-003", "CHRG-011"],  "mileageAtLastService": 28000},
    "LUC-003": {"vehicleId": "LUC-003", "totalServices": 3,  "lastServiceDate": "2025-02-20", "recurringIssues": [],                              "recentFaultCodes": ["SUSP-014"],              "mileageAtLastService": 18500},
    "LUC-004": {"vehicleId": "LUC-004", "totalServices": 1,  "lastServiceDate": "2024-12-01", "recurringIssues": [],                              "recentFaultCodes": [],                        "mileageAtLastService": 3000},
    "LUC-005": {"vehicleId": "LUC-005", "totalServices": 2,  "lastServiceDate": "2025-03-10", "recurringIssues": [],                              "recentFaultCodes": ["SENS-033"],              "mileageAtLastService": 9000},
    "LUC-006": {"vehicleId": "LUC-006", "totalServices": 1,  "lastServiceDate": "2025-01-15", "recurringIssues": [],                              "recentFaultCodes": [],                        "mileageAtLastService": 4500},
    "LUC-007": {"vehicleId": "LUC-007", "totalServices": 8,  "lastServiceDate": "2024-10-20", "recurringIssues": ["Drivetrain noise", "Suspension wear"], "recentFaultCodes": ["DRV-001", "SUSP-042"], "mileageAtLastService": 43000},
    "LUC-008": {"vehicleId": "LUC-008", "totalServices": 18, "lastServiceDate": "2024-08-15", "recurringIssues": ["Battery degradation", "Motor overheating", "Suspension wear"], "recentFaultCodes": ["BATT-001", "MTR-099", "SUSP-042"], "mileageAtLastService": 92000},
}


def handler(event, context):
    vehicle_id = _get_param(event, "vehicle_id").upper()
    history    = SERVICE_HISTORY.get(vehicle_id)

    if history:
        result = {"found": True, **history}
    else:
        result = {"found": False, "vehicleId": vehicle_id, "totalServices": 0,
                  "recurringIssues": [], "recentFaultCodes": [], "message": f"No service history for {vehicle_id}"}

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
            "function":         event.get("function",    "get_service_history"),
            "functionResponse": {
                "responseBody": {
                    "TEXT": {"body": body}
                }
            }
        }
    }
