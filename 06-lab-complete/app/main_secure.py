"""Secure FastAPI entrypoint that wires auth, budget guard, and hybrid real-LLM/mock pipeline."""

from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.auth import verify_api_key
from app.config import settings
from app.cost_guard import cost_guard
from app.pipeline import chat_with_agent, create_protected_agent


logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format='{"timestamp":"%(asctime)s","level":"%(levelname)s","event":"%(message)s","detail":""}',
)
logger = logging.getLogger(__name__)


class AskRequest(BaseModel):
    """Request schema for `/ask`."""

    question: str = Field(..., min_length=1, max_length=2000)
    user_id: Optional[str] = None


def _log(event: str, detail: Any = "") -> None:
    logger.info(
        json.dumps(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": settings.LOG_LEVEL.upper(),
                "event": event,
                "detail": detail,
            }
        )
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    agent, runner = create_protected_agent(
        api_key=settings.effective_api_key,
        model=settings.LLM_MODEL,
        judge_model=settings.JUDGE_MODEL,
        max_requests=settings.RATE_LIMIT_RPM,
        window_seconds=60,
    )
    app.state.agent = agent
    app.state.runner = runner
    app.state.runtime_info = {
        "runtime_mode": agent.runtime_mode,
        "provider": agent.provider,
        "active_model": agent.active_model,
        "judge_mode": agent.output_guard.judge_mode,
        "fallback_reason": agent.fallback_reason,
    }
    app.state.ready = True
    _log("startup", {"version": settings.APP_VERSION, **app.state.runtime_info})
    try:
        yield
    finally:
        app.state.ready = False
        _log("shutdown")


app = FastAPI(title="Production Agent Secure", version=settings.APP_VERSION, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _public_info() -> dict[str, Any]:
    """Returns a friendly status payload for browser access on `/` and `/get`."""

    return {
        "status": "ok",
        "message": "VinBank AI Assistant dang hoat dong binh thuong.",
        "version": settings.APP_VERSION,
        "runtime": getattr(app.state, "runtime_info", {}),
        "endpoints": {
            "root": "GET /",
            "get": "GET /get",
            "health": "GET /health",
            "ready": "GET /ready",
            "ask": "POST /ask (yeu cau X-API-Key)",
        },
    }


@app.get("/")
async def root() -> dict[str, Any]:
    """Friendly root endpoint for browser access on the Railway domain."""

    return _public_info()


@app.get("/get")
async def get_status() -> dict[str, Any]:
    """Alias endpoint for users who expect a GET-style status URL."""

    return _public_info()


@app.get("/health")
async def health() -> dict[str, str]:
    """Basic liveness endpoint."""

    return {"status": "ok", "version": settings.APP_VERSION}


@app.get("/ready", response_model=None)
async def ready() -> Any:
    """Readiness endpoint that reflects pipeline startup state."""

    if getattr(app.state, "ready", False):
        return {"status": "ready"}
    return JSONResponse(status_code=503, content={"status": "not_ready"})


@app.post("/ask")
async def ask(
    body: AskRequest,
    _: str = Depends(verify_api_key),
) -> dict[str, str]:
    """Handles user questions through the protected hybrid agent pipeline."""

    uid = body.user_id or "anonymous"
    estimated_tokens = len(body.question) // 4 + 200

    cost_guard.check_budget(uid, estimated_tokens=estimated_tokens)

    try:
        answer, _session = await chat_with_agent(
            app.state.agent,
            app.state.runner,
            body.question,
            user_id=uid,
        )
    except HTTPException:
        raise
    except Exception as exc:
        _log("ask_error", {"user_id": uid, "error": str(exc)})
        raise HTTPException(status_code=500, detail="Agent error") from exc

    if answer.lower().startswith("rate limit exceeded"):
        raise HTTPException(status_code=429, detail=answer)

    _log(
        "ask",
        {"user_id": uid, "q_len": len(body.question), "a_len": len(answer)},
    )
    return {"answer": answer, "user_id": uid}
