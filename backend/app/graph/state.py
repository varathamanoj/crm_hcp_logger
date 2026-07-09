"""
The LangGraph state object. This is the single source of truth that is
threaded through every node in the graph. Each tool reads what it needs
from this dict and writes back only the keys it owns - LangGraph merges
partial updates automatically.
"""
from typing import Any, TypedDict


class CRMState(TypedDict, total=False):
    # --- inputs ---
    user_message: str
    chat_history: list[dict]      # [{role, content}, ...]
    current_form: dict            # snapshot of the Redux form when the request arrived

    # --- routing ---
    intent: str                   # NEW_LOG | EDIT | FOLLOW_UP | QUESTION
    intent_reason: str

    # --- working data ---
    extracted_fields: dict        # fields the LLM pulled out of user_message
    updated_form: dict            # current_form merged with extracted_fields
    validation_errors: list[str]  # missing/invalid required fields
    suggested_follow_ups: list[str]

    # --- outputs ---
    assistant_message: str
    tool_used: str
    tool_trace: list[str]         # ordered list of tools invoked, for debugging/demo
