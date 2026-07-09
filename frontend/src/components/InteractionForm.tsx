import { saveInteraction } from "../api/client";
import { setSaved, setSaving } from "../store/slices/interactionSlice";
import { useAppDispatch, useAppSelector } from "../store/hooks";
import FormField from "./FormField";

const SENTIMENT_STYLES: Record<string, string> = {
  Positive: "bg-sentiment-positiveBg text-sentiment-positive border-sentiment-positive/30",
  Neutral: "bg-sentiment-neutralBg text-sentiment-neutral border-sentiment-neutral/30",
  Negative: "bg-sentiment-negativeBg text-sentiment-negative border-sentiment-negative/30",
};

function Chip({ text }: { text: string }) {
  return (
    <span className="inline-flex items-center rounded-full bg-brand-50 px-2.5 py-1 text-[12px] font-medium text-brand-700">
      {text}
    </span>
  );
}

function Empty() {
  return <span className="text-muted/70">—</span>;
}

export default function InteractionForm() {
  const dispatch = useAppDispatch();
  const { form, lastUpdatedFields, isSaving, savedSuccessfully } = useAppSelector(
    (s) => s.interaction
  );
  const validationErrors = useAppSelector((s) => s.chat.validationErrors);

  const isHighlighted = (field: string) => lastUpdatedFields.includes(field);

  const handleSave = async () => {
    dispatch(setSaving(true));
    try {
      await saveInteraction(form);
      dispatch(setSaved(true));
    } catch (err) {
      console.error("Failed to save interaction", err);
      dispatch(setSaved(false));
    } finally {
      dispatch(setSaving(false));
    }
  };

  return (
    <div className="flex h-full flex-col overflow-y-auto bg-surface p-6">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h1 className="text-[19px] font-semibold tracking-tight text-ink">Log HCP Interaction</h1>
          <p className="mt-0.5 text-[13px] text-muted">
            Read-only — captured entirely from the AI Assistant chat →
          </p>
        </div>
        <button
          onClick={handleSave}
          disabled={isSaving || validationErrors.length > 0}
          className="rounded-md bg-brand-500 px-4 py-2 text-[13px] font-semibold text-white transition hover:bg-brand-600 disabled:cursor-not-allowed disabled:bg-line disabled:text-muted"
        >
          {isSaving ? "Saving…" : savedSuccessfully ? "Saved ✓" : "Save Interaction"}
        </button>
      </div>

      {validationErrors.length > 0 && (
        <div className="mb-4 rounded-md border border-sentiment-neutral/30 bg-sentiment-neutralBg px-3.5 py-2.5 text-[13px] text-sentiment-neutral">
          Still missing: {validationErrors.join(", ")}
        </div>
      )}

      <div className="grid grid-cols-2 gap-4">
        <FormField label="HCP Name" highlighted={isHighlighted("hcp_name")}>
          {form.hcp_name ?? <Empty />}
        </FormField>
        <FormField label="Interaction Type" highlighted={isHighlighted("interaction_type")}>
          {form.interaction_type ?? <Empty />}
        </FormField>
        <FormField label="Date" highlighted={isHighlighted("date")}>
          {form.date
  ? new Date(form.date).toLocaleDateString("en-GB")
  : <Empty />}
        </FormField>
        <FormField label="Time" highlighted={isHighlighted("time")}>
          {form.time ? (
  new Date(`1970-01-01T${form.time}`).toLocaleTimeString("en-US", {
    hour: "numeric",
    minute: "2-digit",
    hour12: true,
  })
) : (
  <Empty />
)}
        </FormField>

        <FormField label="Attendees" highlighted={isHighlighted("attendees")} className="col-span-2">
          {form.attendees.length ? (
            <div className="flex flex-wrap gap-1.5">
              {form.attendees.map((a) => (
                <Chip key={a} text={a} />
              ))}
            </div>
          ) : (
            <Empty />
          )}
        </FormField>

        <FormField
          label="Topics Discussed"
          highlighted={isHighlighted("topics_discussed")}
          className="col-span-2"
        >
          {form.topics_discussed ?? <Empty />}
        </FormField>

        <FormField label="Materials Shared" highlighted={isHighlighted("materials_shared")}>
          {form.materials_shared.length ? (
            <div className="flex flex-wrap gap-1.5">
              {form.materials_shared.map((m) => (
                <Chip key={m} text={m} />
              ))}
            </div>
          ) : (
            <Empty />
          )}
        </FormField>

        <FormField label="Samples Distributed" highlighted={isHighlighted("samples_distributed")}>
          {form.samples_distributed.length ? (
            <div className="flex flex-wrap gap-1.5">
              {form.samples_distributed.map((s) => (
                <Chip key={s} text={s} />
              ))}
            </div>
          ) : (
            <Empty />
          )}
        </FormField>

        <FormField
          label="Observed / Inferred HCP Sentiment"
          highlighted={isHighlighted("sentiment")}
          className="col-span-2"
        >
          {form.sentiment ? (
            <span
              className={`inline-flex items-center rounded-full border px-3 py-1 text-[12px] font-semibold ${SENTIMENT_STYLES[form.sentiment]}`}
            >
              {form.sentiment}
            </span>
          ) : (
            <Empty />
          )}
        </FormField>

        <FormField label="Outcomes" highlighted={isHighlighted("outcomes")} className="col-span-2">
          {form.outcomes ?? <Empty />}
        </FormField>

        <FormField
          label="Follow-up Actions"
          highlighted={isHighlighted("follow_up_actions")}
          className="col-span-2"
        >
          {form.follow_up_actions.length ? (
            <ul className="list-inside list-disc space-y-1">
              {form.follow_up_actions.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
          ) : (
            <Empty />
          )}
        </FormField>
      </div>
    </div>
  );
}
