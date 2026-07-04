import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# Mock vehicle data — LUC-001 through LUC-008
VEHICLES = {
    "LUC-001": {"model": "Lucid Air Grand Touring", "year": 2023, "vin": "VIN-GT-001", "mileage": 18500, "owner": "John Smith"},
    "LUC-002": {"model": "Lucid Air Pure",          "year": 2022, "vin": "VIN-PR-002", "mileage": 32000, "owner": "Emily Chen"},
    "LUC-003": {"model": "Lucid Air Touring",       "year": 2023, "vin": "VIN-TR-003", "mileage": 9800,  "owner": "Michael Lee"},
    "LUC-004": {"model": "Lucid Air Sapphire",      "year": 2024, "vin": "VIN-SP-004", "mileage": 4200,  "owner": "Sarah Johnson"},
    "LUC-005": {"model": "Lucid Gravity SUV",       "year": 2024, "vin": "VIN-GR-005", "mileage": 6100,  "owner": "David Kim"},
    "LUC-006": {"model": "Lucid Gravity SUV",       "year": 2024, "vin": "VIN-GR-006", "mileage": 3500,  "owner": "Lisa Wang"},
    "LUC-007": {"model": "Lucid Air Grand Touring", "year": 2022, "vin": "VIN-GT-007", "mileage": 45000, "owner": "Robert Brown"},
    "LUC-008": {"model": "Lucid Air Pure",          "year": 2021, "vin": "VIN-PR-008", "mileage": 58000, "owner": "Maria Garcia"},
}


@tool
def lookup_vehicle(vehicle_id: str) -> str:
    """Look up vehicle details by vehicle ID. Returns model, year, VIN, mileage and owner information."""
    logger.info(f"[VEHICLE-TOOL] Looking up vehicle: {vehicle_id}")

    vehicle = VEHICLES.get(vehicle_id.upper())
    if not vehicle:
        return f'{{"found": false, "message": "Vehicle {vehicle_id} not found in fleet registry"}}'

    return f"""{{
        "found": true,
        "vehicleId": "{vehicle_id}",
        "model": "{vehicle['model']}",
        "year": {vehicle['year']},
        "vin": "{vehicle['vin']}",
        "mileage": {vehicle['mileage']},
        "owner": "{vehicle['owner']}"
    }}"""
