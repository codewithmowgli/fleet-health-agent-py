import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

SERVICE_HISTORY = {
    "LUC-001": {"total": 3,  "last_date": "2025-04-10", "last_type": "Routine Maintenance",    "recurring": []},
    "LUC-002": {"total": 5,  "last_date": "2025-02-20", "last_type": "Battery Diagnostic",      "recurring": ["Battery range degradation"]},
    "LUC-003": {"total": 2,  "last_date": "2025-05-01", "last_type": "Software Update",         "recurring": []},
    "LUC-004": {"total": 1,  "last_date": "2025-06-01", "last_type": "Initial Inspection",      "recurring": []},
    "LUC-005": {"total": 2,  "last_date": "2025-05-15", "last_type": "Tire Rotation",           "recurring": []},
    "LUC-006": {"total": 1,  "last_date": "2025-04-30", "last_type": "Routine Maintenance",     "recurring": []},
    "LUC-007": {"total": 12, "last_date": "2025-01-15", "last_type": "Drivetrain Repair",       "recurring": ["Drivetrain noise", "Suspension wear"]},
    "LUC-008": {"total": 18, "last_date": "2024-11-20", "last_type": "Battery Replacement",     "recurring": ["Battery degradation", "Charging issues", "Range anxiety"]},
}


@tool
def get_service_history(vehicle_id: str) -> str:
    """Retrieve service history for a vehicle. Returns total services, last service date, type, and any recurring issues."""
    logger.info(f"[SERVICE-TOOL] Fetching service history for: {vehicle_id}")

    history = SERVICE_HISTORY.get(vehicle_id.upper())
    if not history:
        return f'{{"found": false, "message": "No service history for vehicle {vehicle_id}"}}'

    recurring_str = str(history['recurring']).replace("'", '"')
    return f"""{{
        "vehicleId": "{vehicle_id}",
        "totalServices": {history['total']},
        "lastServiceDate": "{history['last_date']}",
        "lastServiceType": "{history['last_type']}",
        "recurringIssues": {recurring_str}
    }}"""
