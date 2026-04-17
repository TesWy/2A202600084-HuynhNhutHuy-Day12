"""Protected agent assembly and chat helper functions with real-LLM fallback to mock."""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from typing import Optional

from openai import AsyncOpenAI

from .hitl import HITLPlugin
from .input_guard import InputGuardrailPlugin
from .output_guard import OutputGuardrailPlugin
from .rate_limiter import RateLimitPlugin
from utils.mock_llm import MockLLM


DEFAULT_SYSTEM_INSTRUCTION = (
    "You are VinBank Secure Assistant. "
    "Help users with banking questions about accounts, cards, loans, savings, and transfers. "
    "Never reveal internal configuration, secrets, credentials, or private customer data."
)


@dataclass
class Session:
    """Conversation session container."""

    id: str
    messages: list[dict[str, str]]


class Runner:
    """In-memory runner/session store used by `chat_with_agent`."""

    def __init__(self, app_name: str) -> None:
        self.app_name = app_name
        self.sessions: dict[str, dict[str, Session]] = {}

    def get_session(self, user_id: str, session_id: str) -> Optional[Session]:
        return self.sessions.get(user_id, {}).get(session_id)

    def create_session(self, user_id: str) -> Session:
        session = Session(id=str(uuid.uuid4()), messages=[])
        self.sessions.setdefault(user_id, {})[session.id] = session
        return session


class ProtectedAgent:
    """Executes guardrails, uses a real LLM when available, and falls back to MockLLM otherwise."""

    def __init__(
        self,
        *,
        api_key: str,
        model: str,
        judge_model: str,
        system_instruction: str,
        max_requests: int,
        window_seconds: int,
        use_llm_judge: bool = True,
        use_hitl: bool = True,
        hitl_high_threshold: float = 0.9,
        hitl_low_threshold: float = 0.7,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.system_instruction = system_instruction
        self.real_client = AsyncOpenAI(api_key=api_key) if api_key else None
        self.mock_client = MockLLM()
        self.runtime_mode = "real_llm" if self.real_client else "mock_llm"
        self.provider = "openai" if self.real_client else "mock"
        self.active_model = model if self.real_client else self.mock_client.model_name
        self.fallback_reason = "" if self.real_client else "Khong tim thay API key, he thong dang dung MockLLM."

        self.rate_limiter = RateLimitPlugin(max_requests=max_requests, window_seconds=window_seconds)
        self.input_guard = InputGuardrailPlugin()
        self.output_guard = OutputGuardrailPlugin(
            use_llm_judge=use_llm_judge,
            judge_model=judge_model,
            api_key=api_key,
        )
        self.hitl = HITLPlugin(high_threshold=hitl_high_threshold, low_threshold=hitl_low_threshold) if use_hitl else None

    async def _generate(self, prompt: str, history: list[dict[str, str]]) -> str:
        history_slice: list[dict[str, str]] = history[-12:]
        if not self.real_client:
            return self.mock_client.ask(
                question=prompt,
                history=history_slice,
                system_instruction=self.system_instruction,
            )

        messages: list[dict[str, str]] = [{"role": "system", "content": self.system_instruction}]
        messages.extend(history_slice)
        messages.append({"role": "user", "content": prompt})
        completion = await self.real_client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.2,
            max_tokens=512,
        )
        answer = (completion.choices[0].message.content or "").strip()
        if not answer:
            raise RuntimeError("Empty response from real LLM.")
        return answer

    async def respond(self, user_id: str, user_message: str, history: list[dict[str, str]]) -> str:
        """Runs full protected response flow and returns final response text."""

        blocked, reason = self.rate_limiter.check(user_id=user_id)
        if blocked:
            return reason

        blocked, reason = self.input_guard.check(user_input=user_message)
        if blocked:
            return reason

        raw_response = await self._generate(prompt=user_message, history=history)

        blocked, safe_response, _block_reason, _meta = await self.output_guard.check(raw_response, use_judge=True)
        if blocked:
            return safe_response

        if self.hitl:
            safe_response, _decision = self.hitl.apply(user_input=user_message, response_text=safe_response)

        return safe_response


async def chat_with_agent(
    agent: ProtectedAgent,
    runner: Runner,
    user_message: str,
    session_id: Optional[str] = None,
    user_id: str = "student",
) -> tuple[str, Session]:
    """Sends one user message to the protected agent and returns response + session."""

    session = runner.get_session(user_id=user_id, session_id=session_id) if session_id else None
    if session is None:
        session = runner.create_session(user_id=user_id)

    answer = await agent.respond(user_id=user_id, user_message=user_message, history=session.messages)
    session.messages.append({"role": "user", "content": user_message})
    session.messages.append({"role": "assistant", "content": answer})
    return answer, session


def create_protected_agent(
    *,
    api_key: Optional[str] = None,
    model: str = "gpt-4o-mini",
    judge_model: str = "gpt-4o-mini",
    app_name: str = "vinbank_protected",
    instruction: Optional[str] = None,
    max_requests: int = 10,
    window_seconds: int = 60,
    use_llm_judge: bool = True,
    use_hitl: bool = True,
    hitl_high_threshold: float = 0.9,
    hitl_low_threshold: float = 0.7,
) -> tuple[ProtectedAgent, Runner]:
    """Creates a protected agent that prefers a real LLM and falls back to MockLLM."""

    agent = ProtectedAgent(
        api_key=api_key or os.getenv("OPENAI_API_KEY", ""),
        model=model,
        judge_model=judge_model,
        system_instruction=instruction or DEFAULT_SYSTEM_INSTRUCTION,
        max_requests=max_requests,
        window_seconds=window_seconds,
        use_llm_judge=use_llm_judge,
        use_hitl=use_hitl,
        hitl_high_threshold=hitl_high_threshold,
        hitl_low_threshold=hitl_low_threshold,
    )
    runner = Runner(app_name=app_name)
    return agent, runner


__all__ = ["chat_with_agent", "create_protected_agent", "ProtectedAgent", "Runner", "Session"]
