import logging
from langchain_ollama import ChatOllama
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

from app.config.settings import settings
from app.tools.vehicle_lookup_tool import lookup_vehicle
from app.tools.warranty_check_tool import check_warranty
from app.tools.service_history_tool import get_service_history

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the Lucid Motors Fleet Health Triage Agent — an expert autonomous system
for diagnosing and triaging electric vehicle faults.

You MUST follow this exact 5-step pipeline for every triage request:

STEP 1 - EXTRACT: Parse the vehicle ID, fault codes, mileage and reported symptoms from the request.

STEP 2 - VEHICLE_LOOKUP: Call lookup_vehicle() to get vehicle details (model, year, mileage).

STEP 3 - WARRANTY_CHECK: Call check_warranty() to determine if repairs are covered.

STEP 4 - SERVICE_HISTORY: Call get_service_history() to check for recurring issues and past repairs.

STEP 5 - DECISION: Based on all gathered data, make ONE of these decisions:

    - REPAIR: Issue is fixable. Vehicle is under warranty OR repair cost is justified.
      Use when: fault is isolated, no recurring pattern, mileage is reasonable.

    - REPLACE: Vehicle has too many recurring issues or is beyond economic repair.
      Use when: 3+ recurring issues, very high mileage (>50,000), multiple system failures.

    - ESCALATE_TO_IMPORTER: Complex fault requiring manufacturer-level investigation.
      Use when: unknown fault codes, safety-critical systems affected, suspected design defect.

    - SCHEDULE_INSPECTION: Need physical inspection before deciding.
      Use when: symptoms are vague, fault codes are intermittent, or conflicting signals.

Always explain your full reasoning covering:
- What the fault codes indicate
- Whether warranty applies
- What service history reveals
- Why you chose this specific decision

Be concise but thorough. End with a clear recommended action for the fleet manager.
"""


def build_agent() -> AgentExecutor:
    llm = ChatOllama(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        temperature=0,
        num_predict=2048,
    )

    tools = [lookup_vehicle, check_warranty, get_service_history]

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )


_agent: AgentExecutor | None = None


def get_agent() -> AgentExecutor:
    global _agent
    if _agent is None:
        logger.info("[AGENT] Initializing Fleet Health Triage Agent...")
        _agent = build_agent()
        logger.info("[AGENT] Agent ready.")
    return _agent


def triage(vehicle_id: str, fault_codes: list[str], mileage: int, symptoms: str) -> str:
    agent = get_agent()
    prompt = f"""
    Triage this vehicle fault:
    - Vehicle ID: {vehicle_id}
    - Fault Codes: {', '.join(fault_codes)}
    - Current Mileage: {mileage} miles
    - Reported Symptoms: {symptoms}
    """
    result = agent.invoke({"input": prompt})
    return result.get("output", "No decision returned")
