import { createSlice, type PayloadAction } from "@reduxjs/toolkit";
import type { ChatMessage } from "../../types";

interface ChatState {
  messages: ChatMessage[];
  isThinking: boolean;
  lastToolUsed: string | null;
  lastIntent: string | null;
  validationErrors: string[];
  suggestedFollowUps: string[];
}

const initialState: ChatState = {
  messages: [
    {
      role: "assistant",
      content:
        'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
    },
  ],
  isThinking: false,
  lastToolUsed: null,
  lastIntent: null,
  validationErrors: [],
  suggestedFollowUps: [],
};

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addMessage(state, action: PayloadAction<ChatMessage>) {
      state.messages.push(action.payload);
    },
    setThinking(state, action: PayloadAction<boolean>) {
      state.isThinking = action.payload;
    },
    setAgentMeta(
      state,
      action: PayloadAction<{
        toolUsed: string;
        intent: string;
        validationErrors: string[];
        suggestedFollowUps: string[];
      }>
    ) {
      state.lastToolUsed = action.payload.toolUsed;
      state.lastIntent = action.payload.intent;
      state.validationErrors = action.payload.validationErrors;
      state.suggestedFollowUps = action.payload.suggestedFollowUps;
    },
  },
});

export const { addMessage, setThinking, setAgentMeta } = chatSlice.actions;
export default chatSlice.reducer;
