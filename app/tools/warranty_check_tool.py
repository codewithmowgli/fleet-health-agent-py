import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

WARRANTY_DATA = {
    "LUC-001": {"under_warranty": True,  "expiry": "2027-06-01", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-002": {"under_warranty": True,  "expiry": "2026-03-15", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-003": {"under_warranty": True,  "expiry": "2027-11-20", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-004": {"under_warranty": True,  "expiry": "2028-02-10", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-005": {"under_warranty": True,  "expiry": "2028-05-30", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-006": {"under_warranty": True,  "expiry": "2028-07-15", "coverage": "Comprehensive — Battery, Drivetrain, Full Vehicle"},
    "LUC-007": {"under_warranty": False, "expiry": "2025-01-01", "coverage": "Expired — Battery only extended warranty"},
    "LUC-008": {"under_warranty": False, "expiry": "2024-06-01", "coverage": "Expired — No active coverage"},
}


@tool
def check_warranty(vehicle_id: str) -> str:
    """Check warranty status for a vehicle. Returns whether vehicle is under warranty, expiry date and coverage type."""
    logger.info(f"[WARRANTY-TOOL] Checking warranty for: {vehicle_id}")

    warranty = WARRANTY_DATA.get(vehicle_id.upper())
    if not warranty:
        return f'{{"found": false, "message": "No warranty record for vehicle {vehicle_id}"}}'

    return f"""{{
        "vehicleId": "{vehicle_id}",
        "underWarranty": {str(warranty['under_warranty']).lower()},
        "warrantyExpiry": "{warranty['expiry']}",
        "coverageType": "{warranty['coverage']}"
    }}"""
