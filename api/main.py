from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from src.llm import generate_answer
from src.rag import KnowledgeRetriever

app = FastAPI(title="AI Customer Support Copilot", version="1.0.0")
retriever = KnowledgeRetriever()

class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=2000)

@app.get("/health")
def health():
    return {"status": "ok", "articles_indexed": len(retriever.articles)}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        matches = retriever.search(request.question)
        return {"answer": generate_answer(request.question, matches), "sources": [{"title": m["title"], "score": round(m["score"], 4)} for m in matches]}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/reload")
def reload_knowledge_base():
    try:
        count = retriever.reload()
        return {"message": "Knowledge base reloaded", "articles_indexed": count}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
