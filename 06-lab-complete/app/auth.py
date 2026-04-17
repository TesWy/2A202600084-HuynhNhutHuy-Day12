"""Authentication dependency for API key validation in FastAPI routes."""

from __future__ import annotations

import json
import logging
import secrets
from datetime import datetime, timezone

from fastapi import Header, HTTPException

from app.config import settings

logger = logging.getLogger(__name__)


def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    """Validates the `X-API-Key` request header against configured API key."""

    if x_api_key is None or not secrets.compare_digest(x_api_key, settings.AGENT_API_KEY):
        logger.warning(
            json.dumps(
                {
                    "event": "auth_failed",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "detail": "Provided API key did not match configured key.",
                }
            )
        )
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key
