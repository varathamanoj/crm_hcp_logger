export type InteractionType = "Meeting" | "Call" | "Email" | "Conference" | "Virtual Meeting";
export type Sentiment = "Positive" | "Neutral" | "Negative";
export type Intent = "NEW_LOG" | "EDIT" | "FOLLOW_UP" | "QUESTION";

export interface InteractionForm {
  hcp_name: string | null;
  interaction_type: InteractionType | null;
  date: string | null; // YYYY-MM-DD
  time: string | null; // HH:MM
  attendees: string[];
  topics_discussed: string | null;
  materials_shared: string[];
  samples_distributed: string[];
  sentiment: Sentiment | null;
  outcomes: string | null;
  follow_up_actions: string[];
}

export const emptyForm: InteractionForm = {
  hcp_name: null,
  interaction_type: null,
  date: null,
  time: null,
  attendees: [],
  topics_discussed: null,
  materials_shared: [],
  samples_distributed: [],
  sentiment: null,
  outcomes: null,
  follow_up_actions: [],
};

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatRequest {
  message: string;
  current_form: InteractionForm;
  chat_history: ChatMessage[];
}

export interface ChatResponse {
  updated_form: InteractionForm;
  assistant_message: string;
  tool_used: string;
  intent: Intent | string;
  validation_errors: string[];
  suggested_follow_ups: string[];
}
