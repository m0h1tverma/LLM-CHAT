"""Unit and API tests for ChatLLM Studio."""

from __future__ import annotations

import os
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app import db
from app.config import get_settings
from app.main import app


@pytest.fixture()
def client(tmp_path):
    os.environ["DATABASE_PATH"] = str(tmp_path / "test_chat.db")
    os.environ["LLM_API_KEY"] = "test-key"
    get_settings.cache_clear()
    db.init_db()
    with TestClient(app) as c:
        yield c
    get_settings.cache_clear()


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_config_reports_configured(client):
    res = client.get("/api/config")
    assert res.status_code == 200
    data = res.json()
    assert data["configured"] is True
    assert "model" in data


def test_conversation_crud(client):
    created = client.post("/api/conversations", json={"title": "Test Chat"})
    assert created.status_code == 201
    cid = created.json()["id"]

    listing = client.get("/api/conversations")
    assert len(listing.json()) == 1

    renamed = client.patch(f"/api/conversations/{cid}", json={"title": "Renamed"})
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "Renamed"

    deleted = client.delete(f"/api/conversations/{cid}")
    assert deleted.status_code == 204
    assert client.get("/api/conversations").json() == []


def test_stream_chat_persists_messages(client):
    conv = client.post("/api/conversations", json={"title": "New Chat"}).json()
    cid = conv["id"]

    class FakeLLM:
        async def stream_chat(self, messages, **kwargs):
            for tok in ["Hello", " ", "world!"]:
                yield tok

    with patch("app.main.get_llm_client", return_value=FakeLLM()):
        res = client.post(
            f"/api/conversations/{cid}/chat/stream",
            json={"message": "Say hello"},
        )
        assert res.status_code == 200
        assert "event: token" in res.text
        assert "event: done" in res.text

    detail = client.get(f"/api/conversations/{cid}").json()
    assert detail["title"] == "Say hello"
    assert len(detail["messages"]) == 2
    assert detail["messages"][1]["content"] == "Hello world!"
