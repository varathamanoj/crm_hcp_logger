# AI-First CRM — HCP Interaction Logger

A chat-only CRM module for pharmaceutical field reps. The interaction form on
the left is **read-only** — every field is populated by a **LangGraph agent**
that interprets natural-language chat messages on the right, extracts
structured CRM data, and patches it into Redux state.

> Users never type into the form. The only input surface is the AI Assistant chat.

---

## Why this isn't "just a chatbot that fills a form"

The brief asks for an **AI Agent**, not a single LLM call. Concretely, that
means:

- A user turn can mean different things — a new log, a correction to a field
  already on the form, a request for follow-up ideas, or a plain question —
  and the agent has to **route** to the right behavior, not just extract
  fields every time.
- Corrections ("Sorry, that's not Dr Smith, it's Dr John") require **reading
  prior state and writing a targeted diff**, not re-extracting from scratch.
- Before anything is considered "save-ready," required fields are checked
  deterministically — the agent should ask for what's missing rather than
  invent it.

LangGraph is used to express this as an explicit, inspectable graph rather
than a pile of if/else around one prompt.

---

## Architecture

```
┌─────────────────────────┐        POST /api/chat        ┌──────────────────────────┐
│   React + Redux Toolkit │ ─────────────────────────────▶│      FastAPI backend     │
│                          │                               │                          │
│  ┌────────────────────┐ │        { updated_form,        │   ┌──────────────────┐   │
│  │ Read-only Interact- │◀│──────── assistant_message, ───│───│  LangGraph Agent  │   │
│  │ ion Form (left)     │ │          tool_used, intent }   │   └──────────────────┘   │
│  └────────────────────┘ │                               │            │              │
│  ┌────────────────────┐ │                               │            ▼              │
│  │ AI Assistant Chat   │ │                               │   Groq LLM (gemma2-9b-it)│
│  │ (right, only input) │ │                               │                          │
│  └────────────────────┘ │                               │   Postgres / MySQL (save)│
└─────────────────────────┘                               └──────────────────────────┘
```

- The frontend never contains business logic beyond "render the form state
  Redux has" and "send the chat message." All interpretation happens
  server-side in the graph, so the agent's behavior is independent of the
  client.
- The backend always returns the **full** updated form, not a diff — this
  keeps the frontend a dumb, predictable renderer (`patchForm(response)`),
  and keeps LangGraph's `updated_form` as the single source of truth per
  turn.

---

## LangGraph flow

```
START
  │
  ▼
SentimentDecisionTool  (classifies intent: NEW_LOG / EDIT / FOLLOW_UP / QUESTION,
  │                      infers sentiment when applicable)
  │
  ├── NEW_LOG ─────▶ LogInteractionTool ──▶ ValidationTool ──▶ FollowupRecommendationTool ──▶ compose_response ──▶ END
  │
  ├── EDIT ────────▶ EditInteractionTool ─▶ ValidationTool ──▶ FollowupRecommendationTool ──▶ compose_response ──▶ END
  │
  ├── FOLLOW_UP ───▶ FollowupRecommendationTool ─────────────────────────────────────────▶ compose_response ──▶ END
  │
  └── QUESTION ────▶ answer_question (plain LLM reply, form untouched) ───────────────────▶ compose_response ──▶ END
```

State is a single `CRMState` `TypedDict` (`backend/app/graph/state.py`)
threaded through every node. Each tool is a pure function
`(CRMState) -> CRMState` that returns a partial update, which keeps every
tool independently unit-testable outside of LangGraph.

## The five tools

| # | Tool | File | Role |
|---|------|------|------|
| 1 | **LogInteractionTool** *(mandatory)* | `graph/tools/log_interaction.py` | Uses the LLM to extract structured fields (HCP name, type, date, topics, materials, sentiment, outcomes...) from free-text. Never invents a value that wasn't mentioned. |
| 2 | **EditInteractionTool** *(mandatory)* | `graph/tools/edit_interaction.py` | Given the *current* form and a correction message, returns only the changed fields and merges them in — everything else is left untouched. |
| 3 | **SentimentDecisionTool** | `graph/tools/sentiment_decision.py` | The routing brain. Classifies the turn as `NEW_LOG` / `EDIT` / `FOLLOW_UP` / `QUESTION` and infers HCP sentiment when relevant, so the graph can branch intelligently instead of always assuming "new log." |
| 4 | **FollowupRecommendationTool** | `graph/tools/followup_recommendation.py` | Given topics/outcomes already captured, asks the LLM for 2–4 concrete next-step actions (e.g. "Send Phase III study PDF") and appends them to `follow_up_actions`. |
| 5 | **ValidationTool** | `graph/tools/validation.py` | Deterministic (no LLM) check for required fields (HCP name, interaction type, date, topics). Returns what's missing so the assistant asks for it instead of saving incomplete data. |

---

## Tech stack

**Frontend:** React 18, Redux Toolkit, TypeScript, Tailwind CSS, Vite
**Backend:** FastAPI, LangGraph, Pydantic, SQLAlchemy
**LLM:** Groq — `gemma2-9b-it` for extraction/routing, `llama-3.3-70b-versatile` available for richer follow-up reasoning
**Database:** PostgreSQL (MySQL also supported — see `.env.example`)

---

## Project structure

```
crm-hcp-logger/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI app, CORS, startup DB init
│   │   ├── config.py                # env-driven settings
│   │   ├── database.py              # SQLAlchemy engine/session
│   │   ├── models/
│   │   │   ├── schemas.py           # Pydantic request/response contracts
│   │   │   └── db_models.py         # SQLAlchemy ORM model
│   │   ├── graph/
│   │   │   ├── state.py             # CRMState TypedDict
│   │   │   ├── graph.py             # LangGraph wiring
│   │   │   └── tools/               # the 5 tools, one file each
│   │   ├── services/
│   │   │   └── llm_service.py       # Groq client wrapper (JSON-mode + text)
│   │   └── api/
│   │       └── routes.py            # /api/chat, /api/save, /api/interactions
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx                  # two-panel layout
│   │   ├── components/
│   │   │   ├── InteractionForm.tsx  # read-only form, driven by Redux
│   │   │   ├── FormField.tsx        # field wrapper with "just updated" highlight
│   │   │   └── ChatAssistant.tsx    # the only input surface
│   │   ├── store/
│   │   │   ├── store.ts
│   │   │   └── slices/
│   │   │       ├── interactionSlice.ts
│   │   │       └── chatSlice.ts
│   │   ├── api/client.ts            # axios wrapper for /api/chat, /api/save
│   │   └── types/index.ts           # TS types mirroring backend schemas
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
└── README.md
```

---

## Running locally

### Option A — Docker Compose (recommended)

```bash
cp backend/.env.example backend/.env
# edit backend/.env and set GROQ_API_KEY

docker compose up --build
```

- Frontend: http://localhost:5173
- Backend: http://localhost:8000 (docs at `/docs`)

### Option B — Manual

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env: set GROQ_API_KEY, and DATABASE_URL for your local Postgres/MySQL
uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
cp .env.example .env   # VITE_API_URL=http://localhost:8000
npm run dev
```

Get a free Groq API key at https://console.groq.com/keys.

---

## Example interaction

```
User:      "Today I met Dr. Smith. We discussed Product X efficacy.
            He liked it. I gave him brochures."

Agent:     SentimentDecisionTool -> NEW_LOG, sentiment: Positive
           LogInteractionTool    -> extracts hcp_name, interaction_type,
                                     topics_discussed, materials_shared, sentiment
           ValidationTool        -> no missing required fields
           FollowupRecommendationTool -> suggests 2-3 next steps

Response:  "Interaction logged successfully! Captured Dr. Smith,
            sentiment: Positive. I've also added some suggested
            follow-up actions."

User:      "Sorry, that's not Dr Smith. It's Dr John."

Agent:     SentimentDecisionTool -> EDIT
           EditInteractionTool   -> changes only hcp_name

Response:  "Got it, updated hcp_name. name corrected."
```

---

## Design notes

- **Redux is the single source of truth for the form.** The backend always
  returns the complete form (not a patch), so the reducer logic stays
  trivial and there's no risk of client/server state drift.
- **Field-level highlight animation** on the form shows exactly which fields
  the assistant just touched, making the "AI writes, you supervise" model
  visible rather than implicit.
- **ValidationTool is deterministic**, not LLM-based — required-field checks
  don't need a model call, and keeping it rule-based means it can't
  hallucinate a missing field as present.
- **The graph never invents data.** Both extraction tools are explicitly
  instructed to leave a field null rather than guess, and the frontend
  displays an em dash for anything not yet captured.
