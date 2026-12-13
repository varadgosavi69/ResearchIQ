from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import documents, query, auth, projects, papers as papers_router, chat as chat_router

app = FastAPI(
    title="ResearchIQ — AI-Powered Research Assistant",
    version="2.0.0",
    description="Multi-document research assistant with authentication and project management"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication routes
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])

# Project management routes
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])

# Papers routes
app.include_router(papers_router.router, prefix="/api/projects/{project_id}/papers", tags=["papers"])

# Chat routes
app.include_router(chat_router.router, prefix="/api/projects/{project_id}/chat", tags=["chat"])

# Document management routes (existing)
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])

# Query/RAG routes (existing)
app.include_router(query.router, prefix="/api", tags=["query"])


@app.get("/")
def health():
    return {"status": "ok", "service": "ResearchIQ backend", "version": "2.0.0"}
