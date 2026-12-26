"""OpenAI-compatible async streaming LLM client."""

from __future__ import annotations

from typing import AsyncGenerator, Dict, List, Optional

from openai import AsyncOpenAI

from app.config import get_settings


class LLMClient:
    """Streams completions from any OpenAI-compatible API endpoint."""

    async def stream_chat(
        self,
        messages: List[Dict[str, str]],
        *,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        settings = get_settings()

        effective_key = (api_key or "").strip() or settings.llm_api_key
        effective_base = (base_url or "").strip() or settings.llm_base_url
        effective_model = (model or "").strip() or settings.llm_model
        effective_temp = temperature if temperature is not None else settings.llm_temperature

        if not effective_key or effective_key == "your-api-key-here":
            raise RuntimeError(
                "No API key configured. Add LLM_API_KEY in .env or enter one in the Settings panel."
            )

        client = AsyncOpenAI(api_key=effective_key, base_url=effective_base)
        stream = await client.chat.completions.create(
            model=effective_model,
            messages=messages,
            temperature=effective_temp,
            max_tokens=settings.llm_max_tokens,
            stream=True,
        )
        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content


def get_llm_client() -> LLMClient:
    return LLMClient()
