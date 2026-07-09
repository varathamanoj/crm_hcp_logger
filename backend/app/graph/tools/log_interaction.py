"""
Tool 1 - LogInteractionTool (mandatory)

Converts a free-text description of an HCP interaction into the
structured fields used by the CRM form. Uses the LLM for entity
extraction/summarization. Never invents values it can't find - if a
field isn't mentioned, it is left null and the ValidationTool decides
whether to ask for it later.
"""
from datetime import date

from app.graph.state import CRMState
from app.services.llm_service import complete_json

SYSTEM_PROMPT = """You are an entity-extraction engine for a pharma CRM.
Extract structured HCP interaction data from the field rep's natural-language
message. Only fill fields that are actually mentioned or clearly implied -
never invent a doctor's name, date, or outcome that wasn't stated.

Today's date is {today}, use it to resolve relative dates like "today" or "yesterday".

Return strict JSON with this shape (use null or [] for anything not mentioned):
{{
  "hcp_name": string | null,
  "interaction_type": "Meeting" | "Call" | "Email" | "Conference" | "Virtual Meeting" | null,
  "date": "YYYY-MM-DD" | null,
  "time": "HH:MM" | null,
  "attendees": string[],
  "topics_discussed": string | null,
  "materials_shared": string[],
  "samples_distributed": string[],
  "sentiment": "Positive" | "Neutral" | "Negative" | null,
  "outcomes": string | null,
  "follow_up_actions": string[]
}}
"""


def run(state: CRMState) -> CRMState:
    prompt = SYSTEM_PROMPT.format(today=date.today().isoformat())
    result = complete_json(prompt, state["user_message"])

    # Merge: new extraction takes priority, but don't overwrite with nulls/empties
    merged = dict(state.get("extracted_fields", {}))
    for key, value in result.items():
        if value not in (None, "", []):
            merged[key] = value

    current_form = dict(state.get("current_form", {}))
    updated_form = {**current_form, **merged}

    trace = list(state.get("tool_trace", []))
    trace.append("LogInteractionTool")

    return {
        **state,
        "extracted_fields": merged,
        "updated_form": updated_form,
        "tool_used": "LogInteractionTool",
        "tool_trace": trace,
    }
