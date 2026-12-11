import json
import uuid
from datetime import date, datetime
from langchain_core.runnables import RunnableConfig
from app.agent.state import AgentState
from app.agent.llm import call_llm, router_model_name
from app.schemas.interaction import InteractionCreate
from app.services import hcp_service, interaction_service

async def run(state: AgentState, config: RunnableConfig) -> AgentState:
    db = config.get("configurable", {}).get("db")
    if not db:
        state["tool_result"] = {"error": "Database session not provided in config"}
        return state

    tool_args = state.get("tool_args") or {}
    raw_input = state.get("raw_input", "")

    if not tool_args.get("hcp_name") or not tool_args.get("date"):
        prompt = f"""Extract follow-up scheduling details from the prompt.
Today's date is {date.today().isoformat()}.
Output JSON object: {{"hcp_name": "Dr. Name", "date": "YYYY-MM-DD", "time": "HH:MM"}}. Use null for missing fields.
"""
        res = await call_llm(
            system_prompt=prompt,
            user_prompt=raw_input,
            model=router_model_name(),
            response_format={"type": "json_object"}
        )
        try:
            tool_args = json.loads(res)
        except json.JSONDecodeError:
            tool_args = {}

    hcp_name = tool_args.get("hcp_name")
    date_text = tool_args.get("date")
    if not hcp_name or not date_text:
        state["tool_result"] = {
            "status": "error",
            "message": "Please provide both an HCP name and a follow-up date."
        }
        return state

    try:
        date_val = date.fromisoformat(date_text)
    except (TypeError, ValueError):
        state["tool_result"] = {
            "status": "error",
            "message": f"Could not schedule the follow-up because '{date_text}' is not a valid date."
        }
        return state

    time_val = tool_args.get("time")
    if time_val:
        try:
            parsed_time = None
            for time_format in ("%H:%M", "%H:%M:%S", "%I:%M %p", "%I %p", "%I:%M%p", "%I%p"):
                try:
                    parsed_time = datetime.strptime(time_val, time_format)
                    break
                except ValueError:
                    continue
            if parsed_time is None:
                raise ValueError
            time_val = parsed_time.strftime("%H:%M")
        except (TypeError, ValueError):
            state["tool_result"] = {
                "status": "error",
                "message": f"Could not schedule the follow-up because '{time_val}' is not a valid time."
            }
            return state

    hcp_match = None
    hcps = await hcp_service.search_hcps(db, query=hcp_name)
    if hcps:
        hcp_match = hcps[0]

    if not hcp_match:
        state["tool_result"] = {
            "status": "error",
            "message": f"Could not find HCP '{hcp_name}' to schedule the follow-up."
        }
        return state

    appointment_label = f" on {date_val}"
    if time_val:
        appointment_label += f" at {time_val}"
    summary = f"Scheduled follow-up appointment with {hcp_match.name}{appointment_label}."
    interaction_in = InteractionCreate(
        hcp_id=hcp_match.id,
        visit_date=date_val,
        raw_notes=summary,
        summary=summary,
        extracted_entities={
            "record_type": "scheduled_followup",
            "status": "scheduled",
            "appointment_time": time_val,
        },
        source="scheduled",
    )
    representative_id = uuid.UUID(state["representative_id"])
    interaction = await interaction_service.create_interaction(
        db, interaction_in, representative_id
    )

    state["tool_result"] = {
        "status": "success",
        "interaction_id": str(interaction.id),
        "hcp_name": hcp_match.name,
        "date": str(date_val),
        "time": time_val,
        "message": f"Follow-up appointment saved to Interaction History for {hcp_match.name}{appointment_label}."
    }
    state["tool_calls_made"].append({
        "tool": "schedule_followup",
        "args": {
            "hcp_name": hcp_match.name,
            "date": str(date_val),
            "time": time_val,
            "interaction_id": str(interaction.id),
        }
    })
    return state
