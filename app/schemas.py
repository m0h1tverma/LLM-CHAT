"""Pydantic request and response models."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    created_at: str


class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str


class ConversationDetail(ConversationSummary):
    messages: List[MessageOut] = Field(default_factory=list)


class ConversationCreate(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=200)


class ConversationUpdate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=16000)
    model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    system_prompt: Optional[str] = Field(default=None, max_length=4000)
    api_key: Optional[str] = None
    base_url: Optional[str] = None


class ConfigResponse(BaseModel):
    configured: bool
    base_url: str
    model: str
    temperature: float
    system_prompt: str
