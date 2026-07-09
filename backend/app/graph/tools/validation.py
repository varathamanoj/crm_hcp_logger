"""
Tool 5 - ValidationTool

Deterministic, no LLM call needed - this is a rules check, not a
generation task. Confirms the minimum required fields are present
before the form could be considered "save-ready", and produces a
human-friendly list of what's still missing. Never invents values to
fill gaps.
"""
from app.graph.state import CRMState

REQUIRED_FIELDS = {
    "hcp_name": "HCP Name",
    "interaction_type": "Interaction Type",
    "date": "Date",
    "topics_discussed": "Topics Discussed",
}


def run(state: CRMState) -> CRMState:
    form = state.get("updated_form") or state.get("current_form", {})

    missing = [
        label for field, label in REQUIRED_FIELDS.items() if not form.get(field)
    ]

    trace = list(state.get("tool_trace", []))
    trace.append("ValidationTool")

    return {
        **state,
        "validation_errors": missing,
        "tool_trace": trace,
    }
