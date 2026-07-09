import axios from "axios";
import type { ChatRequest, ChatResponse, InteractionForm } from "../types";

const BASE_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

const client = axios.create({ baseURL: BASE_URL, timeout: 30000 });

export async function sendChatMessage(payload: ChatRequest): Promise<ChatResponse> {
  const { data } = await client.post<ChatResponse>("/api/chat", payload);
  return data;
}

export async function saveInteraction(form: InteractionForm) {
  const { data } = await client.post("/api/save", form);
  return data;
}
