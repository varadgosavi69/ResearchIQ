# ResAI — Multi-Document Research Assistant

Upload PDFs, DOCX files, PowerPoints, or plain text and ask questions in natural language. Answers include citations pointing back to the exact source documents.

![ResAI Screenshot](docs/screenshot.png)

## Features

- Upload multiple documents (PDF, DOCX, TXT, PPTX)
- Ask questions — get answers with source citations
- Delete individual documents; index updates automatically
- Supports **OpenAI** (GPT-4o-mini) and **Google Gemini** (free tier)

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI, LangChain, FAISS |
| Embeddings / LLM | OpenAI or Google Gemini |
| Document Parsing | pypdf, docx2txt, python-pptx |
| Frontend | React, Vite, Tailwind CSS |

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env — add your GOOGLE_API_KEY or OPENAI_API_KEY

uvicorn main:app --reload
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173).

### Get a free API key

- **Google Gemini** (recommended for free tier): [aistudio.google.com](https://aistudio.google.com) → Get API Key
- **OpenAI**: [platform.openai.com](https://platform.openai.com) → API Keys

## Project Structure

```
resai/
├── backend/
│   ├── main.py              # FastAPI app + CORS
│   ├── routes/
│   │   ├── documents.py     # Upload / list / delete
│   │   └── query.py         # RAG question answering
│   ├── services/
│   │   ├── ingestion.py     # Document parsing & chunking
│   │   └── rag.py           # LLM + embeddings setup
│   ├── storage/
│   │   └── vector_store.py  # In-memory FAISS index
│   └── models/schemas.py    # Pydantic models
└── frontend/
    └── src/
        ├── App.jsx
        ├── components/
        │   ├── Sidebar.jsx   # Upload + document list
        │   ├── ChatPanel.jsx # Chat interface
        │   └── Message.jsx   # Message with citations
        └── api/client.js     # Axios API wrapper
```

## How It Works

1. **Upload** — documents are parsed, split into 1000-token chunks, and embedded into a FAISS vector index
2. **Query** — your question is embedded, top-5 similar chunks are retrieved, and an LLM generates an answer grounded in those chunks
3. **Citations** — each answer links back to the exact source document and page
