# Fleet Health Triage Agent (Python)

Python implementation of the Lucid Motors Fleet Health Triage Agent using **FastAPI + LangChain + Ollama**.

> Java version: [fleet-health-agent](https://github.com/codewithmowgli/fleet-health-agent)

## Pipeline
```
EXTRACT → VEHICLE_LOOKUP → WARRANTY_CHECK → SERVICE_HISTORY → DECISION
```

## Decisions
| Decision | When |
|---|---|
| `REPAIR` | Isolated fault, under warranty, reasonable mileage |
| `REPLACE` | Recurring issues, high mileage, multiple failures |
| `ESCALATE_TO_IMPORTER` | Safety-critical, unknown fault codes, design defect suspected |
| `SCHEDULE_INSPECTION` | Vague symptoms, intermittent faults |

## Mock Fleet — LUC-001 to LUC-008
Lucid Air (Pure, Touring, Grand Touring, Sapphire) + Lucid Gravity SUV

## Stack
- Python 3.12, FastAPI, LangChain, Ollama (llama3.1)

## Run Locally
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

## API Docs
http://localhost:8080/docs

## Run Tests
```bash
pytest tests/ -v
```

## Sample Request
```bash
curl -X POST http://localhost:8080/api/v1/fleet/triage \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "LUC-007",
    "fault_codes": ["DRV-001", "SUSP-042"],
    "mileage": 45000,
    "reported_symptoms": "Unusual noise from drivetrain, suspension feels loose"
  }'
```

## Author
Dilip Agnihotri — github.com/codewithmowgli

