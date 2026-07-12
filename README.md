# ResAI — Multi-Document Research Assistant

Upload PDFs, DOCX files, PowerPoints, or plain text and ask questions in natural language. Answers stream back token-by-token with **citations** pointing to the exact source document and page.

[![CI](https://github.com/Gutta09/resai/actions/workflows/ci.yml/badge.svg)](https://github.com/Gutta09/resai/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

![ResAI screenshot](docs/screenshot.png)

## How it works

```
Upload doc ─▶ parse (pypdf/docx2txt/python-pptx) ─▶ chunk (1000/200 overlap)
                                                        │
                                                embed ─▶ FAISS index
                                                        │
Ask a question ─▶ similarity search (top-k) ─▶ context + chat history
                                                        │
                              LLM answers from ONLY that context, streamed;
                              citations returned alongside the answer
```

The prompt constrains the model to the retrieved context — if the answer isn't in your documents, it says so instead of inventing one.

## Features

- **Multi-format upload** — PDF, DOCX, TXT, PPTX (25 MB cap per file)
- **Streaming answers** with **source citations** (document + page + excerpt)
- **Conversation memory** — follow-up questions keep prior turns in context
- **Delete a document** and the FAISS index rebuilds automatically
- **Provider-flexible** — picks the first configured key: Groq → OpenAI → Gemini

## Provider options

The backend selects a provider at runtime by which key is set (`backend/services/rag.py`):

| Priority | Provider | LLM | Embeddings |
|---|---|---|---|
| 1 | **Groq** (free, fast) | `llama-3.3-70b-versatile` | `all-MiniLM-L6-v2` (local, HuggingFace) |
| 2 | OpenAI | `gpt-4o-mini` | `text-embedding-3-small` |
| 3 | Google Gemini | `gemini-1.5-flash` | `gemini-embedding-001` |

Groq is the recommended default — the LLM is free and embeddings run locally, so a full demo costs nothing.

## Tech stack

| Layer | Tech |
|---|---|
| Backend | FastAPI, LangChain, FAISS (in-memory vector store) |
| Document parsing | pypdf, docx2txt, python-pptx |
| Frontend | React, Vite, Tailwind CSS (streaming SSE client) |

## Quick start

**Backend:**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # add GROQ_API_KEY (or OPENAI_API_KEY / GOOGLE_API_KEY)
uvicorn main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev               # http://localhost:5173
```

**Tests:**

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest tests -q   # formatting/citation logic + request validation
```

### Get a free key

- **Groq** (recommended): [console.groq.com](https://console.groq.com) → API Keys
- **Google Gemini**: [aistudio.google.com](https://aistudio.google.com) → Get API Key
- **OpenAI**: [platform.openai.com](https://platform.openai.com) → API Keys

## Project structure

```
backend/
├── main.py                # FastAPI app + CORS
├── routes/
│   ├── documents.py       # Upload / list / delete
│   └── query.py           # RAG question answering (+ streaming)
├── services/
│   ├── ingestion.py       # Document parsing & chunking
│   ├── rag.py             # Provider selection, prompt, streaming chain
│   └── formatting.py      # Pure context/citation/history formatting (tested)
├── storage/vector_store.py  # In-memory FAISS index
├── models/schemas.py      # Pydantic request/response models (bounded)
└── tests/                 # pytest: formatting + validation
frontend/
└── src/
    ├── components/{Sidebar,ChatPanel,Message}.jsx
    └── api/client.js      # streaming SSE client
```

## Design notes / limitations

- **Single-user by design.** The FAISS index is an in-process singleton — one person, one document set. Multi-tenant would need per-user indexes and auth.
- Deleting a document **rebuilds the whole index** (re-embeds remaining chunks). Fine for a personal research set; a production system would use a vector DB with per-vector deletes.
- The index is in memory — restarting the server clears uploaded documents.
