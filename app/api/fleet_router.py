from fastapi import APIRouter
from app.models.schemas import TriageRequest
from app.agent.fleet_health_agent import triage

router = APIRouter(prefix="/api/v1/fleet", tags=["Fleet Health Triage Agent"])


@router.post("/triage", summary="Triage a vehicle fault — runs 5-step autonomous pipeline")
def triage_vehicle(request: TriageRequest):
    result = triage(
        vehicle_id=request.vehicle_id,
        fault_codes=request.fault_codes,
        mileage=request.mileage,
        symptoms=request.reported_symptoms
    )
    return {"vehicle_id": request.vehicle_id, "result": result}


@router.get("/vehicles", summary="List all vehicles in the mock fleet registry")
def list_vehicles():
    from app.tools.vehicle_lookup_tool import VEHICLES
    return VEHICLES


@router.get("/vehicles/{vehicle_id}", summary="Get details for a specific vehicle")
def get_vehicle(vehicle_id: str):
    from app.tools.vehicle_lookup_tool import lookup_vehicle
    return {"result": lookup_vehicle.invoke({"vehicle_id": vehicle_id})}
