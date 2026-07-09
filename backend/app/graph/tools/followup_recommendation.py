"""
Tool 4 - FollowupRecommendationTool

Given the (mostly complete) interaction - topics discussed, sentiment,
outcomes - suggests concrete next-step CRM actions and appends them to
follow_up_actions on the form. Skipped for pure EDIT/QUESTION turns
where there isn't enough context yet.
"""
from app.graph.state import CRMState
from app.services.llm_service import complete_json

SYSTEM_PROMPT = """You are a pharmaceutical sales strategy assistant.
Given a logged HCP interaction, suggest 2-4 concrete, specific follow-up
actions a field rep should take next. Ground suggestions in what was
actually discussed - don't give generic advice.

Examples of good suggestions: "Schedule follow-up meeting in 2 weeks",
"Send OncoBoost Phase III study PDF", "Invite to Q3 advisory board webinar".

Return strict JSON:
{ "follow_up_actions": string[] }
"""


def run(state: CRMState) -> CRMState:
    form = state.get("updated_form") or state.get("current_form", {})

    # Not enough signal yet (no topics/outcomes) - skip gracefully.
    if not (form.get("topics_discussed") or form.get("outcomes")):
        trace = list(state.get("tool_trace", []))
        trace.append("FollowupRecommendationTool (skipped - insufficient context)")
        return {**state, "tool_trace": trace}

    user_prompt = f"Interaction details: {form}"
    result = complete_json(SYSTEM_PROMPT, user_prompt, temperature=0.5)
    suggestions = result.get("follow_up_actions", [])

    existing = list(form.get("follow_up_actions", []))
    merged_actions = existing + [s for s in suggestions if s not in existing]
    updated_form = {**form, "follow_up_actions": merged_actions}

    trace = list(state.get("tool_trace", []))
    trace.append("FollowupRecommendationTool")

    return {
        **state,
        "updated_form": updated_form,
        "suggested_follow_ups": suggestions,
        "tool_trace": trace,
    }
