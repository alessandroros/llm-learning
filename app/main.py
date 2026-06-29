from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import time
import json

from app.ollama_client import chat_with_ollama
from app.rag import load_docs_from_data_dir, simple_retrieve, build_context
from app.schemas import RagAnswer

app = FastAPI(title="GenAI Logistics Lab")

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    model: str = "qwen2.5:7b"
    temperature: float = 0.2

class ChatResponse(BaseModel):
    answer: str
    model: str
    latency_ms: int

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        start = time.time()
        answer = chat_with_ollama(
            model=req.model,
            user_message=req.message,
            temperature=req.temperature,
        )
        latency_ms = int((time.time() - start) * 1000)
        return ChatResponse(answer=answer, model=req.model, latency_ms=latency_ms)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat_structured", response_model=RagAnswer)
def chat_structured(req: ChatRequest):
    try:
        all_docs = load_docs_from_data_dir()
        top_docs = simple_retrieve(req.message, docs=all_docs, k=3)
        context = build_context(top_docs)

        prompt = f"""
Return ONLY valid JSON (no markdown, no extra text) with:
{{
  "answer": "string",
  "confidence": 0.0,
  "citations": ["DOC_ID"],
  "follow_up_question": null
}}

Rules:
- Use only the provided context.
- If context is insufficient, answer that clearly and set confidence <= 0.4.
- citations must contain only doc IDs that appear in context.

Context:
{context}

User question:
{req.message}
"""

        raw = chat_with_ollama(
            model=req.model,
            user_message=prompt,
            temperature=0.0,
            format_json=True,   # key upgrade
        )

        data = json.loads(raw)
        return RagAnswer(**data)

    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Model did not return valid JSON.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))