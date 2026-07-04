from pydantic import BaseModel, Field
from enum import Enum
from typing import Optional


class TriageDecision(str, Enum):
    REPAIR = "REPAIR"
    REPLACE = "REPLACE"
    ESCALATE_TO_IMPORTER = "ESCALATE_TO_IMPORTER"
    SCHEDULE_INSPECTION = "SCHEDULE_INSPECTION"


class TriageRequest(BaseModel):
    vehicle_id: str = Field(..., description="Vehicle ID e.g. LUC-001")
    fault_codes: list[str] = Field(..., description="List of fault codes reported")
    mileage: int = Field(..., description="Current vehicle mileage")
    reported_symptoms: str = Field(..., description="Driver reported symptoms")


class VehicleDetails(BaseModel):
    vehicle_id: str
    model: str
    year: int
    vin: str
    mileage: int
    owner: str


class WarrantyInfo(BaseModel):
    vehicle_id: str
    under_warranty: bool
    warranty_expiry: str
    coverage_type: str


class ServiceHistory(BaseModel):
    vehicle_id: str
    total_services: int
    last_service_date: str
    last_service_type: str
    recurring_issues: list[str]


class TriageResponse(BaseModel):
    vehicle_id: str
    decision: TriageDecision
    reasoning: str
    fault_codes: list[str]
    recommended_action: str
    priority: str  # LOW | MEDIUM | HIGH | CRITICAL
