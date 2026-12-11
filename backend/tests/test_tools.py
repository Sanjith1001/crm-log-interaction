import asyncio
import uuid
from datetime import date
from types import SimpleNamespace
from unittest.mock import AsyncMock

from app.agent.nodes import router
from app.agent.tools import edit_interaction, log_interaction, schedule_followup
from app.models.hcp import Hcp
from app.models.prescription_preference import PrescriptionPreference


def test_schedule_followup_saves_appointment_to_interaction_history(monkeypatch) -> None:
    hcp = SimpleNamespace(id=uuid.uuid4(), name="Dr. Rao")
    interaction = SimpleNamespace(id=uuid.uuid4())
    create_interaction = AsyncMock(return_value=interaction)
    monkeypatch.setattr(
        schedule_followup.hcp_service, "search_hcps", AsyncMock(return_value=[hcp])
    )
    monkeypatch.setattr(
        schedule_followup.interaction_service, "create_interaction", create_interaction
    )

    state = {
        "tool_args": {
            "hcp_name": "Dr. Rao",
            "date": "2026-12-13",
            "time": "7:30 PM",
        },
        "representative_id": str(uuid.uuid4()),
        "tool_calls_made": [],
    }

    result = asyncio.run(
        schedule_followup.run(state, {"configurable": {"db": object()}})
    )

    saved_interaction = create_interaction.await_args.args[1]
    assert saved_interaction.hcp_id == hcp.id
    assert saved_interaction.visit_date == date(2026, 12, 13)
    assert saved_interaction.source == "scheduled"
    assert saved_interaction.extracted_entities == {
        "record_type": "scheduled_followup",
        "status": "scheduled",
        "appointment_time": "19:30",
    }
    assert result["tool_result"]["status"] == "success"
    assert result["tool_result"]["interaction_id"] == str(interaction.id)


def test_schedule_followup_rejects_invalid_date(monkeypatch) -> None:
    create_interaction = AsyncMock()
    monkeypatch.setattr(
        schedule_followup.interaction_service, "create_interaction", create_interaction
    )
    state = {
        "tool_args": {"hcp_name": "Dr. Rao", "date": "not-a-date"},
        "representative_id": str(uuid.uuid4()),
        "tool_calls_made": [],
    }

    result = asyncio.run(
        schedule_followup.run(state, {"configurable": {"db": object()}})
    )

    assert result["tool_result"]["status"] == "error"
    create_interaction.assert_not_awaited()


def test_router_routes_pending_confirmation_deterministically() -> None:
    pending = {
        "tool": "edit_interaction",
        "args": {"interaction_id": str(uuid.uuid4()), "data": {"summary": "Updated"}},
    }
    state = {
        "input_mode": "chat",
        "raw_input": "yes",
        "pending_confirmation": pending,
    }

    result = asyncio.run(router.router_node(state))

    assert result["selected_tool"] == "edit_interaction"
    assert result["tool_args"] == pending["args"]


def test_log_interaction_form_saves_all_entities_and_dedupes_products(monkeypatch) -> None:
    hcp_id = uuid.uuid4()
    product_id = uuid.uuid4()
    saved_obj = SimpleNamespace(
        id=uuid.uuid4(),
        hcp=SimpleNamespace(name="Dr. Sharma"),
        visit_date=date(2026, 12, 11),
        summary="Discussed Ozempic clinical profile.",
    )
    create_interaction = AsyncMock(return_value=saved_obj)
    monkeypatch.setattr(
        log_interaction.interaction_service, "create_interaction", create_interaction
    )

    state = {
        "tool_args": {
            "form_data": {
                "hcp_id": str(hcp_id),
                "hcp_name": "Dr. Sharma",
                "interaction_type": "Meeting",
                "visit_date": "2026-12-11",
                "visit_time": "19:30",
                "attendees": "Dr. Sharma",
                "notes": "Discussed Ozempic clinical profile.",
                "products_discussed": [str(product_id), str(product_id)],
                "samples_given": [{"product_name": "Ozempic", "qty": 2}],
                "action_items": [{"description": "Send deck", "due_date": "2026-12-15"}],
                "follow_up_date": "2026-12-20",
                "sentiment": "Positive",
                "materials_shared": ["Brochures"],
                "outcomes": "Requested follow-up",
            }
        },
        "raw_input": "{}",
        "representative_id": str(uuid.uuid4()),
        "tool_calls_made": [],
    }

    result = asyncio.run(
        log_interaction.run(state, {"configurable": {"db": object()}})
    )

    saved_in = create_interaction.await_args.args[1]
    assert saved_in.products_discussed == [product_id]
    assert saved_in.summary == "Discussed Ozempic clinical profile."
    assert saved_in.extracted_entities["sentiment"] == "Positive"
    assert saved_in.extracted_entities["materials_shared"] == ["Brochures"]
    assert saved_in.extracted_entities["outcomes"] == "Requested follow-up"
    assert result["tool_calls_made"][0]["tool"] == "log_interaction"


def test_edit_interaction_confirm_keeps_tool_calls_json_serializable(monkeypatch) -> None:
    import json

    interaction_id = uuid.uuid4()
    hcp_id = uuid.uuid4()
    product_id = uuid.uuid4()
    updated_obj = SimpleNamespace(
        id=interaction_id,
        hcp_id=hcp_id,
        hcp=SimpleNamespace(name="Dr. Sharma"),
        visit_date=date(2026, 12, 11),
    )
    monkeypatch.setattr(
        edit_interaction.interaction_service,
        "update_interaction",
        AsyncMock(return_value=updated_obj),
    )
    monkeypatch.setattr(
        edit_interaction.hcp_service,
        "get_hcp_by_id",
        AsyncMock(return_value=SimpleNamespace(name="Dr. Sharma")),
    )

    state = {
        "raw_input": "yes",
        "representative_id": str(uuid.uuid4()),
        "tool_calls_made": [],
        "pending_confirmation": {
            "tool": "edit_interaction",
            "args": {
                "interaction_id": str(interaction_id),
                "data": {"products_discussed": [str(product_id)]},
            },
        },
    }

    result = asyncio.run(
        edit_interaction.run(state, {"configurable": {"db": object()}})
    )

    assert result["pending_confirmation"] is None
    assert json.dumps(result["tool_calls_made"])


def test_hcp_prescription_preferences_property_reads_related_record() -> None:
    hcp = Hcp(
        id=uuid.uuid4(),
        name="Dr. Rao",
        specialty="Cardiology",
        hospital="Apollo Hospital",
        city="Bangalore",
    )
    hcp.prescription_preference_record = PrescriptionPreference(
        hcp_id=hcp.id,
        preferred_product_id=uuid.uuid4(),
        brand_preference="Lipitor",
        patient_volume="high",
        notes="Prefers evening visits.",
    )

    assert hcp.prescription_preferences == {
        "brand_preference": "Lipitor",
        "patient_volume": "high",
        "notes": "Prefers evening visits.",
    }


