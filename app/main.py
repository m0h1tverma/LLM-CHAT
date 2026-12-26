"""FastAPI application: REST API, SSE token streaming, and web UI."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator, Dict, List

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app import db
from app.config import get_settings
from app.llm import get_llm_client
from app.schemas import (
    ChatRequest,
    ConfigResponse,
    ConversationCreate,
    ConversationDetail,
    ConversationSummary,
    ConversationUpdate,
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="ChatLLM Studio",
    version="1.0.0",
    description="ChatGPT-style AI assistant powered by any OpenAI-compatible API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _sse(event: str, payload: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "service": "chatllm-studio"}


@app.get("/api/config", response_model=ConfigResponse)
def get_public_config() -> ConfigResponse:
    settings = get_settings()
    return ConfigResponse(
        configured=settings.is_api_configured,
        base_url=settings.llm_base_url,
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        system_prompt=settings.system_prompt,
    )


@app.get("/api/conversations", response_model=List[ConversationSummary])
def list_conversations():
    return db.list_conversations()


@app.post(
    "/api/conversations",
    response_model=ConversationDetail,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(payload: ConversationCreate):
    return db.create_conversation(title=payload.title)


@app.get("/api/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: str):
    conv = db.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conv


@app.patch("/api/conversations/{conversation_id}", response_model=ConversationSummary)
def rename_conversation(conversation_id: str, payload: ConversationUpdate):
    updated = db.update_conversation_title(conversation_id, payload.title)
    if not updated:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return updated


@app.delete("/api/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: str):
    if not db.delete_conversation(conversation_id):
        raise HTTPException(status_code=404, detail="Conversation not found.")


@app.post("/api/conversations/{conversation_id}/chat/stream")
async def stream_chat(conversation_id: str, payload: ChatRequest) -> StreamingResponse:
    conv = db.get_conversation(conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    settings = get_settings()
    question = payload.message.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    # Auto-title new conversations from the first user prompt
    new_title = conv["title"]
    if conv["title"] == "New Chat" and len(conv["messages"]) == 0:
        compact = " ".join(question.split())
        new_title = (compact[:52] + "…") if len(compact) > 53 else compact
        db.update_conversation_title(conversation_id, new_title)

    # Save user message before streaming
    user_msg = db.add_message(conversation_id, "user", question)

    # Build OpenAI-compatible messages array with full history
    system_prompt = (payload.system_prompt or "").strip() or settings.system_prompt
    messages: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for m in conv["messages"]:
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": question})

    async def event_stream() -> AsyncGenerator[str, None]:
        chunks: List[str] = []
        yield _sse("user_message", {**user_msg, "title": new_title})

        try:
            llm = get_llm_client()
            async for token in llm.stream_chat(
                messages,
                model=payload.model,
                temperature=payload.temperature,
                api_key=payload.api_key,
                base_url=payload.base_url,
            ):
                chunks.append(token)
                yield _sse("token", {"token": token})

            full_reply = "".join(chunks)
            assistant_msg = db.add_message(conversation_id, "assistant", full_reply)
            yield _sse("done", assistant_msg)
        except Exception as exc:
            yield _sse("error", {"detail": str(exc)})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
