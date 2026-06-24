from __future__ import annotations

import asyncio
import json
from typing import Any

from gnawbone.core.providers.base import BaseProvider
from gnawbone.core.providers.message import ChatMessage, ChatResponse


async def _handle_chat(
    provider: BaseProvider,
    messages: list[dict[str, Any]],
    model: str | None = None,
) -> dict[str, Any]:
    msgs = [
        ChatMessage(
            role=m.get("role", "user"),
            content=m.get("content", ""),
        )
        for m in messages
    ]
    response = await provider.chat(msgs, model=model)
    return {
        "content": response.content,
        "finish_reason": response.finish_reason,
        "usage": {
            "input_tokens": response.input_tokens,
            "output_tokens": response.output_tokens,
        },
    }


async def _handle_stream(
    provider: BaseProvider,
    messages: list[dict[str, Any]],
    model: str | None = None,
):
    msgs = [
        ChatMessage(
            role=m.get("role", "user"),
            content=m.get("content", ""),
        )
        for m in messages
    ]
    async for chunk in provider.chat_stream(msgs, model=model):
        yield f"data: {json.dumps({'content': chunk.content, 'done': chunk.done})}\n\n"
    yield "data: [DONE]\n\n"


# FastAPI integration (optional — requires fastapi + uvicorn)
try:
    from fastapi import FastAPI, HTTPException
    from fastapi.responses import StreamingResponse

    def create_app(gb) -> FastAPI:
        app = FastAPI(title="Gnawbone API", version="3.0.0")

        @app.get("/api/v1/health")
        async def health():
            return {"status": "ok", "version": "3.0.0"}

        @app.get("/api/v1/providers")
        async def list_providers():
            return gb.list_providers()

        @app.get("/api/v1/nodes")
        async def list_nodes():
            return gb.list_nodes()

        @app.post("/api/v1/chat/completions")
        async def chat_completions(body: dict[str, Any]):
            provider_name = body.get("provider", "ollama")
            model = body.get("model")
            messages = body.get("messages", [])
            stream = body.get("stream", False)

            provider = gb.providers.get(provider_name)
            if provider is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Provider '{provider_name}' not found",
                )

            if stream:
                return StreamingResponse(
                    _handle_stream(provider, messages, model=model),
                    media_type="text/event-stream",
                )

            result = await _handle_chat(provider, messages, model=model)
            return result

        @app.post("/api/v1/flowchain/run")
        async def run_flowchain(body: dict[str, Any]):
            path = body.get("path", "")
            data = body.get("data")

            try:
                result = gb.run_flowchain(path, data)
                return {"success": True, "data": result}
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))

        return app

except ImportError:
    FastAPI = None

    def create_app(gb):
        raise ImportError(
            "FastAPI is required for REST API. Install with: pip install fastapi uvicorn"
        )


def serve(gb=None, host: str = "0.0.0.0", port: int = 8080) -> None:
    if FastAPI is None:
        raise ImportError(
            "FastAPI is required. Install with: pip install fastapi uvicorn"
        )

    from gnawbone.api.python import Gnawbone

    app = create_app(gb or Gnawbone())

    import uvicorn

    uvicorn.run(app, host=host, port=port)
