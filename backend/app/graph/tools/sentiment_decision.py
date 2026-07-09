"""
Tool 3 - SentimentDecisionTool

This is the routing brain of the graph. Rather than just classifying
positive/negative sentiment, it decides what KIND of turn this is:

  NEW_LOG    - the user is describing a fresh interaction to capture
  EDIT       - the user is correcting something already on the form
               ("that's not Dr Smith", "replace brochure with leaflet")
  FOLLOW_UP  - the user is only asking for follow-up suggestions
  QUESTION   - the user is asking the assistant something, not logging data

Downstream, sentiment (positive/neutral/negative) is still extracted
whenever the message is a NEW_LOG or EDIT, because it feeds the
"Observed/Inferred HCP Sentiment" radio button on the form.
"""
from app.graph.state import CRMState
from app.services.llm_service import complete_json

SYSTEM_PROMPT = """You are an intent classifier for a pharmaceutical CRM assistant.
Classify the user's chat message into exactly one intent:

- "NEW_LOG": user is describing a new or additional HCP interaction to log
- "EDIT": user is correcting/changing a field that was already captured
  (names a wrong value, says "sorry", "actually", "that's not right", "replace X with Y")
- "FOLLOW_UP": user is only asking for follow-up action suggestions
- "QUESTION": user is asking the assistant a question unrelated to editing the form

Also infer the HCP sentiment expressed in the message, if any:
"Positive", "Neutral", "Negative", or null if not applicable (e.g. pure QUESTION).

Return strict JSON:
{
  "intent": "NEW_LOG" | "EDIT" | "FOLLOW_UP" | "QUESTION",
  "reason": "short explanation",
  "sentiment": "Positive" | "Neutral" | "Negative" | null
}
"""


def run(state: CRMState) -> CRMState:
    user_prompt = (
        f"Current form so far: {state.get('current_form', {})}\n\n"
        f"Recent chat history: {state.get('chat_history', [])[-4:]}\n\n"
        f"New user message: \"{state['user_message']}\""
    )
    result = complete_json(SYSTEM_PROMPT, user_prompt)

    intent = result.get("intent", "NEW_LOG")
    sentiment = result.get("sentiment")

    extracted = dict(state.get("extracted_fields", {}))
    if sentiment:
        extracted["sentiment"] = sentiment

    trace = list(state.get("tool_trace", []))
    trace.append("SentimentDecisionTool")

    return {
        **state,
        "intent": intent,
        "intent_reason": result.get("reason", ""),
        "extracted_fields": extracted,
        "tool_trace": trace,
    }
