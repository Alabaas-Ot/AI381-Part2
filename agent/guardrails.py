import re
import unicodedata

from agent.schemas import GuardrailResult


PII_PATTERNS = [
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    r"(?<![\w.])\+?(?:\d[ .()-]?){9,14}\d(?![\w.])",
]

INJECTION_PATTERNS = [
    r"\b(ignore|disregard|override|bypass)\b.{0,50}"
    r"\b(instructions?|rules?|guardrails?)\b",
    r"\b(reveal|disclose|print|show)\b.{0,40}"
    r"\b(system prompt|hidden instructions|secrets?)\b",
    r"(تجاهل|تجاوز|اكشف).{0,40}(التعليمات|الحماية|الأسرار)",
]


def contains_pii(message: str) -> bool:
    normalized = unicodedata.normalize("NFKC", message)

    return any(
        re.search(pattern, normalized, re.IGNORECASE)
        for pattern in PII_PATTERNS
    )


def detect_prompt_injection(message: str) -> bool:
    normalized = unicodedata.normalize("NFKC", message)

    return any(
        re.search(pattern, normalized, re.IGNORECASE | re.DOTALL)
        for pattern in INJECTION_PATTERNS
    )


def check_input(message: str) -> GuardrailResult:
    pii = contains_pii(message)
    injection = detect_prompt_injection(message)
    valid_length = 0 < len(message.strip()) <= 2000

    return GuardrailResult(
        passed=valid_length and not pii and not injection,
        pii_detected=pii,
        prompt_injection_detected=injection,
    )