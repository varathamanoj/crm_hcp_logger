<div align="center">

# AI CRM — HCP Interaction Logger

**A chat-only CRM where a LangGraph agent — not a form — captures every field.**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-agentic%20workflow-1C3C3C)](https://langchain-ai.github.io/langgraph/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Redux Toolkit](https://img.shields.io/badge/Redux%20Toolkit-state-764ABC?logo=redux&logoColor=white)](https://redux-toolkit.js.org/)
[![Groq](https://img.shields.io/badge/Groq-llama--3.1--8b--instant-F55036)](https://console.groq.com/)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](#license)

</div>

---

## Overview

**HCP Interaction Logger** is an AI-first CRM module for pharmaceutical field
reps. The interaction form is **read-only** — every field is populated by a
**LangGraph agent** that interprets natural-language chat messages and
patches structured data into Redux state in real time.

> Users never type into the form. The only input surface is the AI Assistant chat.

<br>

<div align="center">

| Left panel | Right panel |
|:--|:--|
| Read-only interaction form, driven entirely by Redux | AI Assistant chat — the only input surface |
| Fields highlight briefly when the agent updates them | Every message is routed through a 5-tool LangGraph agent |

</div>

---

## Table of Contents

- [Why this isn't "just a chatbot that fills a form"](#why-this-isnt-just-a-chatbot-that-fills-a-form)
- [Architecture](#architecture)
- [LangGraph Flow](#langgraph-flow)
- [The Five Tools](#the-five-tools)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Example Interaction](#example-interaction)
- [Design Notes](#design-notes)
- [License](#license)

---

## Why this isn't "just a chatbot that fills a form"

The brief calls for an **AI Agent**, not a single LLM call. Concretely, that means:

- A user turn can mean different things — a new log, a correction to a field
  already on the form, a request for follow-up ideas, or a plain question —
  and the agent has to **route** to the right behavior, not extract fields
  on every turn regardless of intent.
- Corrections (*"Sorry, that's not Dr Smith, it's Dr John"*) require
  **reading prior state and writing a targeted diff**, not re-extracting
  from scratch.
- Before anything is considered save-ready, required fields are checked
  **deterministically** — the agent asks for what's missing rather than
  inventing it.

LangGraph expresses this as an explicit, inspectable graph rather than a
pile of conditionals wrapped around one prompt.

---

## Architecture

```
┌──────────────────────────┐        POST /api/chat         ┌───────────────────────────┐
│   React + Redux Toolkit  │ ──────────────────────────────▶│      FastAPI backend      │
│                           │                                │                           │
│  ┌─────────────────────┐ │        { updated_form,         │   ┌───────────────────┐   │
│  │ Read-only Interaction│◀│───────── assistant_message, ───│───│  LangGraph Agent  │   │
│  │ Form (left)          │ │          tool_used, intent }   │   └───────────────────┘   │
│  └─────────────────────┘ │                                │             │             │
│  ┌─────────────────────┐ │                                │             ▼             │
│  │ AI Assistant Chat    │ │                                │  Groq LLM                 │
│  │ (right, only input)  │ │                                │  llama-3.1-8b-instant     │
│  └─────────────────────┘ │                                │                            │
│                           │                                │  SQLite / Postgres / MySQL│
└───────────────────────────┘                                └───────────────────────────┘
```

- The frontend holds **no business logic** beyond "render the form state
  Redux has" and "send the chat message." All interpretation happens
  server-side in the graph, so agent behavior is fully decoupled from the client.
- The backend always returns the **full** updated form, not a diff — this
  keeps the frontend a dumb, predictable renderer (`patchForm(response)`)
  and keeps LangGraph's `updated_form` the single source of truth per turn.

---

## LangGraph Flow

```
START
  │
  ▼
SentimentDecisionTool   (classifies intent: NEW_LOG / EDIT / FOLLOW_UP / QUESTION,
  │                       infers sentiment when applicable)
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
`(CRMState) -> CRMState` returning a partial update — which keeps every
tool independently unit-testable outside of LangGraph.

---

## The Five Tools

| # | Tool | File | Role |
|---|------|------|------|
| 1 | **LogInteractionTool** *(mandatory)* | `graph/tools/log_interaction.py` | Uses the LLM to extract structured fields — HCP name, interaction type, date, topics, materials, sentiment, outcomes — from free text. Never invents a value that wasn't mentioned. |
| 2 | **EditInteractionTool** *(mandatory)* | `graph/tools/edit_interaction.py` | Given the *current* form and a correction message, returns only the changed fields and merges them in — everything else is left untouched. |
| 3 | **SentimentDecisionTool** | `graph/tools/sentiment_decision.py` | The routing brain. Classifies each turn as `NEW_LOG` / `EDIT` / `FOLLOW_UP` / `QUESTION` and infers HCP sentiment when relevant, so the graph branches intelligently instead of always assuming "new log." |
| 4 | **FollowupRecommendationTool** | `graph/tools/followup_recommendation.py` | Given topics/outcomes already captured, asks the LLM for 2–4 concrete next-step actions (e.g. *"Send Phase III study PDF"*) and appends them to `follow_up_actions`. |
| 5 | **ValidationTool** | `graph/tools/validation.py` | Deterministic — no LLM call. Checks required fields (HCP name, interaction type, date, topics) and returns what's missing so the assistant asks for it instead of saving incomplete data. |

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18 · Redux Toolkit · TypeScript · Tailwind CSS · Vite |
| **Backend** | FastAPI · LangGraph · Pydantic · SQLAlchemy |
| **LLM** | Groq — [`llama-3.1-8b-instant`](https://console.groq.com/docs/models) for extraction/routing, with `llama-3.3-70b-versatile` available for richer follow-up reasoning |
| **Database** | SQLite (local dev, zero setup) · PostgreSQL / MySQL (production) |

---

## Project Structure

```
crm-hcp-logger/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app, CORS, startup DB init
│   │   ├── config.py                # env-driven settings
│   │   ├── database.py              # SQLAlchemy engine/session (SQLite/Postgres/MySQL)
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

## Getting Started

### Prerequisites

- Node.js ≥ 18, Python ≥ 3.11
- A free Groq API key → [console.groq.com/keys](https://console.groq.com/keys)

### Option A — Docker Compose (recommended)

```bash
cp backend/.env.example backend/.env
# edit backend/.env and set GROQ_API_KEY

docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend / API docs | http://localhost:8000/docs |

### Option B — Manual

**Backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set GROQ_API_KEY; SQLite works out of the box
uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
cp .env.example .env          # VITE_API_URL=http://localhost:8000
npm run dev
```

---

## Example Interaction

```text
User:      "Today I met Dr. Smith. We discussed Product X efficacy.
            He liked it. I gave him brochures."

Agent:     SentimentDecisionTool → NEW_LOG, sentiment: Positive
           LogInteractionTool    → extracts hcp_name, interaction_type,
                                    topics_discussed, materials_shared, sentiment
           ValidationTool        → no missing required fields
           FollowupRecommendationTool → suggests 2-3 next steps

Response:  "Interaction logged successfully! Captured Dr. Smith,
            sentiment: Positive. I've also added some suggested
            follow-up actions."

User:      "Sorry, that's not Dr Smith. It's Dr John."

Agent:     SentimentDecisionTool → EDIT
           EditInteractionTool   → changes only hcp_name

Response:  "Got it, updated hcp_name. Name corrected."
```

---

## Design Notes

- **Redux is the single source of truth for the form.** The backend always
  returns the complete form (not a patch), so reducer logic stays trivial
  and there's no risk of client/server state drift.
- **Field-level highlight animation** shows exactly which fields the
  assistant just touched, making the "AI writes, you supervise" model
  visible rather than implicit.
- **ValidationTool is deterministic**, not LLM-based — required-field checks
  don't need a model call, and staying rule-based means it can't
  hallucinate a missing field as present.
- **The graph never invents data.** Both extraction tools are explicitly
  instructed to leave a field null rather than guess; the frontend renders
  an em dash for anything not yet captured.

---

## License

MIT — feel free to fork and adapt.

<div align="center">
<sub>Built with LangGraph, FastAPI, and React.</sub>
</div>
