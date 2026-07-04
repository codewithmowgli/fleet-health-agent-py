import logging
from fastapi import FastAPI
from app.api.fleet_router import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s"
)

app = FastAPI(
    title="Lucid Fleet Health Triage Agent",
    description="Autonomous 5-step agentic pipeline for EV fleet diagnostics — Python · FastAPI · LangChain · Ollama",
    version="1.0.0",
)

app.include_router(router)


@app.get("/", tags=["Health"])
def root():
    return {
        "name": "Lucid Fleet Health Triage Agent (Python)",
        "version": "1.0.0",
        "pipeline": "EXTRACT → VEHICLE_LOOKUP → WARRANTY_CHECK → SERVICE_HISTORY → DECISION",
        "decisions": ["REPAIR", "REPLACE", "ESCALATE_TO_IMPORTER", "SCHEDULE_INSPECTION"],
        "stack": "Python · FastAPI · LangChain · Ollama (llama3.1)"
    }
