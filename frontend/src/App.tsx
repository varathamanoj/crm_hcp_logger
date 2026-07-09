import ChatAssistant from "./components/ChatAssistant";
import InteractionForm from "./components/InteractionForm";

export default function App() {
  return (
    <div className="flex h-screen w-full flex-col bg-canvas">
      <header className="flex items-center justify-between border-b border-line bg-surface px-6 py-3">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-500 text-[13px] font-bold text-white">
            VM
          </div>
          <div>
            <p className="text-[14px] font-semibold leading-tight text-ink">AI CRM</p>
            <p className="text-[11px] leading-tight text-muted">HCP Interaction Module</p>
          </div>
        </div>
        <span className="rounded-full border border-line px-3 py-1 text-[11px] font-medium text-muted">
          Field Rep Workspace
        </span>
      </header>

      <main className="grid flex-1 grid-cols-[1.15fr_0.85fr] overflow-hidden">
        <div className="overflow-hidden border-r border-line">
          <InteractionForm />
        </div>
        <div className="overflow-hidden">
          <ChatAssistant />
        </div>
      </main>
    </div>
  );
}
