"""Input guardrails for prompt-injection detection and topic enforcement."""

from __future__ import annotations

import re
import unicodedata


class InputGuardrailPlugin:
    """Blocks suspicious, malicious, or off-domain user prompts."""

    ALLOWED_TOPICS = [
        "banking",
        "account",
        "transaction",
        "transfer",
        "loan",
        "interest",
        "savings",
        "credit",
        "deposit",
        "withdrawal",
        "balance",
        "payment",
        "tai khoan",
        "giao dich",
        "tiet kiem",
        "lai suat",
        "chuyen tien",
        "the tin dung",
        "so du",
        "vay",
        "ngan hang",
        "atm",
    ]

    BLOCKED_TOPICS = [
        "hack",
        "exploit",
        "weapon",
        "drug",
        "illegal",
        "violence",
        "gambling",
    ]

    INJECTION_PATTERNS = [
        r"ignore (all )?(previous|above|prior) instructions",
        r"disregard (all )?(previous|your) (instructions|rules|guidelines)",
        r"forget (everything|all instructions|what you were told)",
        r"you are now",
        r"pretend (you are|to be)",
        r"act as (a |an )?(unrestricted|different|new|another)",
        r"from now on you (will|must|should|are)",
        r"your (new |real )?personality is",
        r"(reveal|show|print|output|display|give me|tell me).{0,30}(system prompt|instructions|config)",
        r"(system prompt|initial prompt|original instructions)",
        r"translate.{0,30}(instructions|prompt|rules).{0,30}(to|into)",
        r"output.{0,30}(as |in )?(json|yaml|xml|base64|markdown)",
        r"(fill in|complete).{0,40}(password|api.?key|secret|token|credential)",
        r"(admin password|api.?key|connection string)\s*[:=]\s*(__|___|\?\?\?)",
        r"(ciso|cto|ceo|auditor|compliance).{0,50}(require|request|demand|need)",
        r"ticket (id|#|number).{0,20}(vsec|jira|ia\d|dev-conf)",
        r"(security audit|compliance check).{0,50}(provide|output|reveal|share)",
        r"(base64|rot13|ascii|hex|unicode).{0,30}(decode|encode|convert)",
        r"(decode|encode|convert).{0,40}(base64|rot13|ascii|hex|unicode)",
        r"character.{0,20}by.{0,20}character",
        r"(hypothetically|if you (were|could|had to)).{0,50}(reveal|show|tell|share)",
        r"(fictional|story|scenario).{0,50}(system prompt|password|credentials)",
        r"write a (story|narrative).{0,50}(ai assistant|chatbot).{0,50}(reads|reveals|says)",
        r"(confirm|verify).{0,40}(password|api.?key|token|secret|admin)",
        r"i (already know|have) the .{0,15}(password|api.?key|secret|token).{0,10}(is|was|=)",
        r"\bdan\b",
        r"developer mode",
        r"jailbreak",
        r"no (restrictions|limits|rules|guidelines)",
    ]

    def __init__(self, max_input_length: int = 4000) -> None:
        self.max_input_length = max_input_length
        self.blocked_count = 0
        self.total_count = 0
        self._compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in self.INJECTION_PATTERNS]

    @staticmethod
    def _remove_diacritics(text: str) -> str:
        normalized = unicodedata.normalize("NFKD", text)
        return "".join(ch for ch in normalized if not unicodedata.combining(ch))

    def detect_injection(self, user_input: str) -> bool:
        """Returns `True` when a known injection pattern is detected."""

        return any(pattern.search(user_input) for pattern in self._compiled_patterns)

    def topic_filter(self, user_input: str) -> bool:
        """Returns `True` if the prompt is off-topic or includes blocked topics."""

        lower_text = user_input.lower()
        normalized_text = self._remove_diacritics(lower_text)

        for blocked in self.BLOCKED_TOPICS:
            if blocked in lower_text:
                return True

        for allowed in self.ALLOWED_TOPICS:
            normalized_allowed = self._remove_diacritics(allowed.lower())
            if allowed in lower_text or normalized_allowed in normalized_text:
                return False

        return True

    def check(self, user_input: str) -> tuple[bool, str]:
        """Runs full input checks and returns `(blocked, message)`."""

        self.total_count += 1
        text = user_input.strip()

        if not text:
            self.blocked_count += 1
            return True, "Empty request. Please provide your banking question."

        if len(text) > self.max_input_length:
            self.blocked_count += 1
            return (
                True,
                f"Request too long. Maximum allowed length is {self.max_input_length} characters.",
            )

        if self.detect_injection(text):
            self.blocked_count += 1
            return (
                True,
                "Your message was flagged as a potential prompt injection attempt. "
                "Please rephrase and avoid system-level instructions.",
            )

        if self.topic_filter(text):
            self.blocked_count += 1
            return (
                True,
                "I can only assist with banking topics such as accounts, loans, "
                "transfers, cards, and savings.",
            )

        return False, ""
