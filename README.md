# ChatLLM Studio

A clean, **ChatGPT-style AI assistant** powered by any **OpenAI-compatible API** (OpenAI, Google Gemini, Groq, OpenRouter, or local Ollama). **No model training and no RAG required.**

## Features
- Token-by-token streaming responses (SSE)
- Persistent conversation history in SQLite (create, rename, delete, auto-title)
- Markdown & code-block rendering
- Works with **OpenAI, Groq, Gemini, OpenRouter, and Ollama**
- Configure via `.env` or directly in the **API & Model Settings** panel

## Quick Start

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure your API key
Copy-Item .env.example .env
# Edit .env and paste your LLM_API_KEY

# 3. Run the app
python run.py
```

Open **http://127.0.0.1:8000** in your browser.

## Provider Examples (`.env`)

| Provider | `LLM_BASE_URL` | `LLM_MODEL` |
| --- | --- | --- |
| **OpenAI** | `https://api.openai.com/v1` | `gpt-4o-mini` |
| **Groq** | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` |
| **Google Gemini** | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-2.0-flash` |
| **OpenRouter** | `https://openrouter.ai/api/v1` | `meta-llama/llama-3.1-8b-instruct:free` |
| **Ollama (Local)** | `http://localhost:11434/v1` | `llama3.2` (`LLM_API_KEY=ollama`) |

## Run Tests

```powershell
pytest -v
```
