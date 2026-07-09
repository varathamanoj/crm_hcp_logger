import { useRef, useState, type FormEvent } from "react";
import { sendChatMessage } from "../api/client";
import { patchForm } from "../store/slices/interactionSlice";
import { addMessage, setAgentMeta, setThinking } from "../store/slices/chatSlice";
import { useAppDispatch, useAppSelector } from "../store/hooks";

const INTENT_LABEL: Record<string, string> = {
  NEW_LOG: "Logged",
  EDIT: "Corrected",
  FOLLOW_UP: "Follow-up",
  QUESTION: "Answered",
};

export default function ChatAssistant() {
  const dispatch = useAppDispatch();
  const { messages, isThinking, lastIntent, lastToolUsed } = useAppSelector((s) => s.chat);
  const form = useAppSelector((s) => s.interaction.form);
  const [draft, setDraft] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const message = draft.trim();
    if (!message || isThinking) return;

    dispatch(addMessage({ role: "user", content: message }));
    setDraft("");
    dispatch(setThinking(true));

    try {
      const response = await sendChatMessage({
        message,
        current_form: form,
        chat_history: messages,
      });

      dispatch(patchForm(response.updated_form));
      dispatch(addMessage({ role: "assistant", content: response.assistant_message }));
      dispatch(
        setAgentMeta({
          toolUsed: response.tool_used,
          intent: response.intent,
          validationErrors: response.validation_errors,
          suggestedFollowUps: response.suggested_follow_ups,
        })
      );
    } catch (err) {
      console.error(err);
      dispatch(
        addMessage({
          role: "assistant",
          content:
            "Something went wrong reaching the agent backend. Please check the server is running and try again.",
        })
      );
    } finally {
      dispatch(setThinking(false));
      requestAnimationFrame(() => {
        scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
      });
    }
  };

  return (
    <div className="flex h-full flex-col bg-canvas">
      <div className="border-b border-line bg-surface px-5 py-4">
        <div className="flex items-center gap-2">
          <span className="flex h-7 w-7 items-center justify-center rounded-full bg-brand-500 text-[13px] text-white">
            ●
          </span>
          <h2 className="text-[14px] font-semibold text-ink">AI Assistant</h2>
        </div>
        <p className="mt-0.5 pl-9 text-[12px] text-muted">
          Log interaction details here via chat
          {lastToolUsed && (
            <span className="ml-2 rounded-full bg-brand-50 px-2 py-0.5 text-[11px] font-medium text-brand-700">
              {INTENT_LABEL[lastIntent ?? ""] ?? lastIntent} · {lastToolUsed}
            </span>
          )}
        </p>
      </div>

      <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto px-5 py-4">
        {messages.map((m, i) => (
          <div
            key={i}
            className={`max-w-[92%] rounded-xl px-4 py-3 text-[13.5px] leading-relaxed ${
              m.role === "user"
                ? "ml-auto border border-line bg-surface text-ink"
                : "mr-auto border border-brand-100 bg-brand-50 text-ink"
            }`}
          >
            {m.content}
          </div>
        ))}
        {isThinking && (
          <div className="mr-auto max-w-[92%] rounded-xl border border-brand-100 bg-brand-50 px-4 py-3 text-[13px] text-muted">
            Thinking…
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="flex items-end gap-2 border-t border-line bg-surface p-4">
        <textarea
  value={draft}
  onChange={(e) => {
    setDraft(e.target.value);

  
    e.target.style.height = "auto";
    e.target.style.height = `${e.target.scrollHeight}px`;
  }}
  onKeyDown={(e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  }}
  rows={3}
  placeholder="Describe interaction..."
  className="min-h-[90px] max-h-[220px] flex-1 resize-none overflow-y-auto rounded-md border border-line bg-canvas px-3 py-2.5 text-[14px] text-ink outline-none focus:border-brand-400"
/>
        <button
          type="submit"
          disabled={isThinking || !draft.trim()}
          className="rounded-md bg-brand-500 px-4 py-2.5 text-[13px] font-semibold text-white transition hover:bg-brand-600 disabled:cursor-not-allowed disabled:bg-line disabled:text-muted"
        >
          Log
        </button>
      </form>
    </div>
  );
}
