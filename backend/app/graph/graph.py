"""
The LangGraph workflow.

Flow:

    START
      |
      v
  sentiment_decision  (classifies intent: NEW_LOG / EDIT / FOLLOW_UP / QUESTION)
      |
      +--- NEW_LOG ----> log_interaction --> validation --> followup_recommendation --> compose_response --> END
      |
      +--- EDIT -------> edit_interaction --> validation --> compose_response --> END
      |
      +--- FOLLOW_UP --> followup_recommendation --> compose_response --> END
      |
      +--- QUESTION ---> answer_question --> compose_response --> END

Every node is a plain function `(CRMState) -> CRMState` (a partial update),
which keeps each tool independently unit-testable outside of LangGraph.
"""
from langgraph.graph import END, StateGraph

from app.graph.state import CRMState
from app.graph.tools import (
    edit_interaction,
    followup_recommendation,
    log_interaction,
    sentiment_decision,
    validation,
)
from app.services.llm_service import complete_text


def answer_question(state: CRMState) -> CRMState:
    """Handles QUESTION intent - conversational reply, form untouched."""
    system_prompt = (
        "You are a helpful assistant embedded in a pharma CRM interaction logger. "
        "Answer the field rep's question briefly and helpfully. Do not fabricate "
        "CRM data you don't have."
    )
    reply = complete_text(system_prompt, state["user_message"])
    trace = list(state.get("tool_trace", []))
    trace.append("QuestionAnswering")
    return {
        **state,
        "assistant_message": reply,
        "tool_used": "QuestionAnswering",
        "updated_form": state.get("current_form", {}),
        "tool_trace": trace,
    }


def compose_response(state: CRMState) -> CRMState:
    """Final node: builds the assistant_message if a tool hasn't already set one."""
    if state.get("assistant_message"):
        return state

    intent = state.get("intent")
    errors = state.get("validation_errors", [])
    form = state.get("updated_form", {})

    if errors:
        missing = ", ".join(errors)
        message = f"I still need a bit more before I can log this: {missing}."
    elif intent == "NEW_LOG":
        parts = []
        if form.get("hcp_name"):
            parts.append(form["hcp_name"])
        if form.get("sentiment"):
            parts.append(f"sentiment: {form['sentiment']}")
        summary = ", ".join(parts) if parts else "the interaction"
        message = f"Interaction logged successfully! Captured {summary}."
        if state.get("suggested_follow_ups"):
            message += " I've also added some suggested follow-up actions."
    elif intent == "FOLLOW_UP":
        message = "Here are some follow-up suggestions based on this interaction."
    else:
        message = "Done."

    return {**state, "assistant_message": message}


def route_by_intent(state: CRMState) -> str:
    return state.get("intent", "NEW_LOG")


def build_graph():
    workflow = StateGraph(CRMState)

    workflow.add_node("sentiment_decision", sentiment_decision.run)
    workflow.add_node("log_interaction", log_interaction.run)
    workflow.add_node("edit_interaction", edit_interaction.run)
    workflow.add_node("followup_recommendation", followup_recommendation.run)
    workflow.add_node("validation", validation.run)
    workflow.add_node("answer_question", answer_question)
    workflow.add_node("compose_response", compose_response)

    workflow.set_entry_point("sentiment_decision")

    workflow.add_conditional_edges(
        "sentiment_decision",
        route_by_intent,
        {
            "NEW_LOG": "log_interaction",
            "EDIT": "edit_interaction",
            "FOLLOW_UP": "followup_recommendation",
            "QUESTION": "answer_question",
        },
    )

    workflow.add_edge("log_interaction", "validation")
    workflow.add_edge("validation", "followup_recommendation")
    workflow.add_edge("followup_recommendation", "compose_response")

    workflow.add_edge("edit_interaction", "validation")
    # NOTE: validation fans out to followup_recommendation for both NEW_LOG and
    # EDIT paths above; FOLLOW_UP-only turns skip validation and go straight
    # from followup_recommendation to compose_response, wired below.
    workflow.add_edge("answer_question", "compose_response")
    workflow.add_edge("compose_response", END)

    return workflow.compile()


# Compiled once at import time and reused across requests.
crm_graph = build_graph()
