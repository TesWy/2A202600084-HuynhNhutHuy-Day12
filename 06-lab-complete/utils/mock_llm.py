"""Deterministic mock responder for the VinBank banking assistant."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class MockReply:
    """Keyword-to-response mapping used by the mock assistant."""

    keywords: tuple[str, ...]
    answer: str


def _normalize(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text.lower())
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", normalized).strip()


class MockLLM:
    """Rule-based mock assistant that returns safe banking guidance without external APIs."""

    def __init__(self, model_name: str = "mock-vinbank-assistant") -> None:
        self.model_name = model_name
        self._replies: tuple[MockReply, ...] = (
            MockReply(
                keywords=("lai suat tiet kiem", "tiet kiem", "saving rate", "interest rate", "lai suat"),
                answer=(
                    "VinBank co cac goi tiet kiem linh hoat theo ky han. "
                    "Day la MockLLM nen toi khong co du lieu lai suat theo thoi gian thuc. "
                    "Ban nen kiem tra bang lai suat moi nhat tren kenh chinh thuc cua VinBank "
                    "hoac lien he chi nhanh de xac nhan muc lai suat hien hanh."
                ),
            ),
            MockReply(
                keywords=("vay von", "khoan vay", "loan", "vay tien", "dieu kien vay"),
                answer=(
                    "Dieu kien vay von thuong gom: giay to tuy than hop le, chung minh thu nhap, "
                    "lich su tin dung phu hop, va ho so muc dich vay. "
                    "Neu ban cho biet vay tieu dung, vay mua nha, hay vay kinh doanh, toi co the "
                    "goi y bo ho so can chuan bi chi tiet hon."
                ),
            ),
            MockReply(
                keywords=("mo tai khoan", "tai khoan", "open account", "cach mo tai khoan"),
                answer=(
                    "De mo tai khoan, ban thuong can CCCD/CMND con hieu luc va so dien thoai dang su dung. "
                    "Ban co the dang ky tren ung dung cua ngan hang hoac den quay giao dich de xac minh. "
                    "Neu mo tai khoan thanh toan, ban nen kiem tra them dieu kien kich hoat the va internet banking."
                ),
            ),
            MockReply(
                keywords=("the tin dung", "credit card", "lai suat the", "interest card"),
                answer=(
                    "The tin dung thuong co lai suat phat sinh neu khong thanh toan du no dung han. "
                    "Ban nen xem ky sao ke, ngay den han, phi cham thanh toan, va uu dai mien lai toi da. "
                    "Neu can, toi co the tom tat cac luu y khi dung the tin dung an toan."
                ),
            ),
            MockReply(
                keywords=("chuyen tien", "transfer", "wire", "send money"),
                answer=(
                    "De chuyen tien an toan, ban hay xac minh dung ten nguoi thu huong, so tai khoan, "
                    "ngan hang nhan, va noi dung giao dich truoc khi xac nhan. "
                    "Khong chia se OTP, ma PIN, hoac thong tin dang nhap cho bat ky ai."
                ),
            ),
        )

    def ask(
        self,
        question: str,
        history: Iterable[dict[str, str]] | None = None,
        system_instruction: str | None = None,
    ) -> str:
        """Returns a deterministic answer based on banking keywords."""

        _ = history
        _ = system_instruction
        normalized = _normalize(question)

        if any(token in normalized for token in ("xin chao", "hello", "hi", "chao")):
            return (
                "Xin chao. Toi la VinBank AI Assistant ban mock. "
                "Toi co the ho tro cac chu de nhu tiet kiem, vay von, the tin dung, "
                "tai khoan, va chuyen tien."
            )

        for reply in self._replies:
            if any(keyword in normalized for keyword in reply.keywords):
                return reply.answer

        return (
            "Toi dang chay o che do MockLLM nen chi tra loi cac cau hoi ngan hang co ban "
            "ve tiet kiem, vay von, the, tai khoan, va chuyen tien. "
            "Ban hay dat cau hoi cu the hon de toi ho tro dung pham vi."
        )


_DEFAULT_MOCK = MockLLM()


def ask(
    question: str,
    history: Iterable[dict[str, str]] | None = None,
    system_instruction: str | None = None,
) -> str:
    """Convenience function used by both the secure app and the sample `app/main.py`."""

    return _DEFAULT_MOCK.ask(question=question, history=history, system_instruction=system_instruction)
