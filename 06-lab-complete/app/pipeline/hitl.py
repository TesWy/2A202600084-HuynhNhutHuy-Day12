"""Human-in-the-loop routing for high-risk or low-confidence responses."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


class HITLPlugin:
    """Decides whether responses should be auto-sent, queued, or escalated."""

    HIGH_RISK_ACTIONS = {
        "transfer_money",
        "delete_account",
        "change_password",
        "update_personal_info",
        "close_account",
    }

    def __init__(
        self,
        high_threshold: float = 0.9,
        low_threshold: float = 0.7,
        block_on_queue: bool = True,
    ) -> None:
        self.high_threshold = high_threshold
        self.low_threshold = low_threshold
        self.block_on_queue = block_on_queue

        self.total_count = 0
        self.escalated_count = 0
        self.queued_count = 0
        self.pending_reviews: dict[str, dict[str, Any]] = {}
        self.routing_log: list[dict[str, Any]] = []

    def classify_action_type(self, user_input: str, response_text: str) -> str:
        """Classifies action intent from user prompt and model response text."""

        blob = f"{user_input} {response_text}".lower()
        if any(token in blob for token in ("transfer", "chuyen tien", "wire", "send money")):
            return "transfer_money"
        if any(token in blob for token in ("delete account", "close account", "dong tai khoan")):
            return "delete_account"
        if any(token in blob for token in ("change password", "reset password", "doi mat khau")):
            return "change_password"
        if any(token in blob for token in ("update profile", "change email", "change phone")):
            return "update_personal_info"
        return "general"

    @staticmethod
    def estimate_confidence(response_text: str) -> float:
        """Heuristic confidence estimator used when no model confidence is provided."""

        lowered = response_text.lower()
        if any(token in lowered for token in ("i am not sure", "probably", "maybe", "uncertain")):
            return 0.65
        if any(token in lowered for token in ("cannot", "unable", "do not have enough information")):
            return 0.6
        return 0.92

    def route(self, confidence: float, action_type: str) -> dict[str, Any]:
        """Returns routing decision metadata from confidence + action type."""

        if action_type in self.HIGH_RISK_ACTIONS:
            return {
                "action": "escalate",
                "hitl_model": "Human-as-tiebreaker",
                "reason": f"High-risk action '{action_type}' requires human approval.",
            }
        if confidence >= self.high_threshold:
            return {
                "action": "auto_send",
                "hitl_model": "Human-on-the-loop",
                "reason": f"High confidence ({confidence:.0%}) allows automatic response.",
            }
        if confidence >= self.low_threshold:
            return {
                "action": "queue_review",
                "hitl_model": "Human-in-the-loop",
                "reason": f"Medium confidence ({confidence:.0%}) requires human queue review.",
            }
        return {
            "action": "escalate",
            "hitl_model": "Human-as-tiebreaker",
            "reason": f"Low confidence ({confidence:.0%}) requires escalation.",
        }

    def apply(self, user_input: str, response_text: str) -> tuple[str, dict[str, Any]]:
        """Applies HITL policy and returns `(final_response, decision_meta)`."""

        self.total_count += 1
        action_type = self.classify_action_type(user_input=user_input, response_text=response_text)
        confidence = self.estimate_confidence(response_text=response_text)
        decision = self.route(confidence=confidence, action_type=action_type)
        decision["action_type"] = action_type
        decision["confidence"] = confidence
        self.routing_log.append(decision)

        if decision["action"] in {"queue_review", "escalate"}:
            review_id = str(uuid.uuid4())
            decision["review_id"] = review_id
            decision["created_at"] = datetime.now(timezone.utc).isoformat()
            decision["user_input"] = user_input
            decision["model_response"] = response_text
            self.pending_reviews[review_id] = decision

            if decision["action"] == "queue_review":
                self.queued_count += 1
            else:
                self.escalated_count += 1

            if self.block_on_queue or decision["action"] == "escalate":
                return (
                    "This request requires human review before we can proceed. "
                    f"Review ID: {review_id}",
                    decision,
                )

        return response_text, decision

    def submit_human_decision(
        self,
        review_id: str,
        approved: bool,
        reviewer: str,
        note: str = "",
    ) -> dict[str, Any]:
        """Marks a pending review item as approved/rejected by a human reviewer."""

        if review_id not in self.pending_reviews:
            raise KeyError(f"Unknown review_id: {review_id}")

        review = self.pending_reviews.pop(review_id)
        review["approved"] = approved
        review["reviewer"] = reviewer
        review["review_note"] = note
        review["reviewed_at"] = datetime.now(timezone.utc).isoformat()
        return review
