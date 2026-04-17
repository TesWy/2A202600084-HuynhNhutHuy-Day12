"""In-memory sliding-window rate limiter for per-user request control."""

from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import DefaultDict, Deque


class RateLimitPlugin:
    """Enforces per-user request limits within a rolling time window."""

    def __init__(self, max_requests: int = 10, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.user_windows: DefaultDict[str, Deque[float]] = defaultdict(deque)
        self.total_count = 0
        self.blocked_count = 0

    def check(self, user_id: str) -> tuple[bool, str]:
        """Returns `(blocked, message)` after applying sliding-window logic."""

        self.total_count += 1
        now = time.time()
        window = self.user_windows[user_id]

        while window and window[0] <= now - self.window_seconds:
            window.popleft()

        if len(window) >= self.max_requests:
            self.blocked_count += 1
            wait_seconds = int(self.window_seconds - (now - window[0]))
            return (
                True,
                f"Rate limit exceeded. Please wait {max(wait_seconds, 1)} seconds before retrying.",
            )

        window.append(now)
        return False, ""
