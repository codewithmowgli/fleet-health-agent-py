"""
Lambda handler for Fleet Health Triage Agent — vehicle_lookup Action Group.
Invoked by AWS Bedrock AgentCore when the agent calls the lookup_vehicle function.
"""
import json

VEHICLES = {
    "LUC-001": {"vehicleId": "LUC-001", "model": "Lucid Air Grand Touring", "year": 2023, "vin": "LAAVGPT1XPA000001", "owner": "John Smith",     "region": "US-West"},
    "LUC-002": {"vehicleId": "LUC-002", "model": "Lucid Air Pure",          "year": 2022, "vin": "LAAVGPT1XPA000002", "owner": "Emily Chen",      "region": "US-East"},
    "LUC-003": {"vehicleId": "LUC-003", "model": "Lucid Air Touring",       "year": 2023, "vin": "LAAVGPT1XPA000003", "owner": "Michael Johnson",  "region": "US-Central"},
    "LUC-004": {"vehicleId": "LUC-004", "model": "Lucid Air Sapphire",      "year": 2024, "vin": "LAAVGPT1XPA000004", "owner": "Sarah Williams",   "region": "US-West"},
    "LUC-005": {"vehicleId": "LUC-005", "model": "Lucid Gravity SUV",       "year": 2024, "vin": "LAAVGPT1XPA000005", "owner": "David Brown",      "region": "US-East"},
    "LUC-006": {"vehicleId": "LUC-006", "model": "Lucid Gravity Grand Touring SUV", "year": 2024, "vin": "LAAVGPT1XPA000006", "owner": "Lisa Davis", "region": "EU-West"},
    "LUC-007": {"vehicleId": "LUC-007", "model": "Lucid Air Grand Touring", "year": 2022, "vin": "LAAVGPT1XPA000007", "owner": "Robert Wilson",    "region": "US-West"},
    "LUC-008": {"vehicleId": "LUC-008", "model": "Lucid Air Pure",          "year": 2020, "vin": "LAAVGPT1XPA000008", "owner": "Jennifer Taylor",  "region": "US-Central"},
}


def handler(event, context):
    """
    Bedrock AgentCore Lambda invocation format:
    {
        "actionGroup": "FleetTools",
        "function":    "lookup_vehicle",
        "parameters":  [{"name": "vehicle_id", "type": "string", "value": "LUC-001"}]
    }
    """
    vehicle_id = _get_param(event, "vehicle_id").upper()
    vehicle    = VEHICLES.get(vehicle_id)

    if vehicle:
        result = {"found": True, **vehicle}
    else:
        result = {"found": False, "vehicleId": vehicle_id, "message": f"Vehicle {vehicle_id} not found in fleet registry"}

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
            "function":         event.get("function",    "lookup_vehicle"),
            "functionResponse": {
                "responseBody": {
                    "TEXT": {"body": body}
                }
            }
        }
    }
