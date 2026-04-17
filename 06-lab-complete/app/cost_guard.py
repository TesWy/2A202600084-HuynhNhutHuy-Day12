"""Simple per-user in-memory budget guard for request cost control."""

from __future__ import annotations

from typing import Dict

from fastapi import HTTPException

from app.config import settings


class CostGuard:
    """Tracks per-user token spending and enforces a configurable USD budget."""

    COST_PER_1K_TOKENS: float = 0.002

    def __init__(self, budget_usd: float = settings.COST_BUDGET_USD) -> None:
        self.budget_usd = budget_usd
        self._usage: Dict[str, float] = {}

    def check_budget(self, user_id: str, estimated_tokens: int = 500) -> None:
        """Accumulates estimated usage and raises 429 when budget is exceeded."""

        current = self._usage.get(user_id, 0.0)
        cost = (estimated_tokens / 1000.0) * self.COST_PER_1K_TOKENS
        new_total = current + cost
        self._usage[user_id] = new_total

        if new_total > self.budget_usd:
            raise HTTPException(status_code=429, detail="Budget exceeded for user")

    def get_usage(self, user_id: str) -> float:
        """Returns cumulative usage (USD) for the given user."""

        return self._usage.get(user_id, 0.0)

    def reset(self, user_id: str) -> None:
        """Resets user usage to zero for testing or session cleanup."""

        self._usage[user_id] = 0.0


cost_guard = CostGuard()
