"""One-command launcher for ChatLLM Studio."""

from __future__ import annotations

import uvicorn

from app.config import get_settings

if __name__ == "__main__":
    settings = get_settings()
    print(f"\n[*] ChatLLM Studio running at: http://{settings.host}:{settings.port}\n")
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
    )
