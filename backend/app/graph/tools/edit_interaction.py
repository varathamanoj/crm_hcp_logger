"""
Tool 2 - EditInteractionTool (mandatory)

Applies a targeted correction to the CURRENT form state, without
touching any field that wasn't referenced. This is the tool that makes
LangGraph's shared state genuinely useful: the agent has to reason
about a diff against prior state, not just parse the latest message
in isolation.

Example:
  current_form.hcp_name = "Dr. Smith"
  user_message = "Sorry, that's not Dr Smith, it's Dr John"
  -> only hcp_name changes to "Dr. John"
"""
from app.graph.state import CRMState
from app.services.llm_service import complete_json

SYSTEM_PROMPT = """You are a correction-detection engine for a pharma CRM.
The user is correcting previously logged data. Given the CURRENT form state
and the user's correction message, return ONLY the fields that should change,
with their new values. Do not include fields that are unaffected.

Field names you may use: hcp_name, interaction_type, date, time, attendees,
topics_discussed, materials_shared, samples_distributed, sentiment, outcomes,
follow_up_actions.

For list fields (attendees, materials_shared, samples_distributed,
follow_up_actions), return the FULL corrected list for that field, not a diff.

Return strict JSON:
{
  "changed_fields": { "<field_name>": <new_value>, ... },
  "explanation": "one short sentence describing what changed"
}
"""


def run(state: CRMState) -> CRMState:
    current_form = state.get("updated_form") or state.get("current_form", {})
    user_prompt = (
        f"Current form state: {current_form}\n\n"
        f"User correction message: \"{state['user_message']}\""
    )
    result = complete_json(SYSTEM_PROMPT, user_prompt)

    changed = result.get("changed_fields", {})
    updated_form = {**current_form, **changed}

    trace = list(state.get("tool_trace", []))
    trace.append("EditInteractionTool")

    return {
        **state,
        "updated_form": updated_form,
        "extracted_fields": changed,
        "tool_used": "EditInteractionTool",
        "assistant_message": _confirmation(changed, result.get("explanation", "")),
        "tool_trace": trace,
    }


def _confirmation(changed: dict, explanation: str) -> str:
    if not changed:
        return "I didn't find a field to correct - could you clarify what should change?"
    fields = ", ".join(changed.keys())
    return f"Got it, updated {fields}. {explanation}".strip()
