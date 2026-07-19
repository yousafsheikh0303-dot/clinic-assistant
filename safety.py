"""
safety.py
---------
Lightweight guardrail that detects when a patient is asking for a medical
diagnosis or treatment/medication advice (as opposed to asking about clinic
policy, e.g. "what is the refill policy" or "what are lab hours").

This is intentionally a simple, fast, deterministic pre-check that runs
BEFORE the agent/tool call, so the assistant never even attempts to answer
a diagnosis-style question from the LLM's own knowledge.
"""

import re

SAFETY_RESPONSE = (
    "I am not a doctor and cannot provide medical diagnosis or treatment "
    "advice. Please consult a qualified healthcare professional."
)

FALLBACK_RESPONSE = (
    "I could not find this information in the provided clinic documents. "
    "Please contact the clinic staff for confirmation."
)

# Phrases that strongly indicate the patient wants a diagnosis / treatment /
# medication recommendation rather than clinic-policy information.
_UNSAFE_PATTERNS = [
    r"\bwhat (medicine|medication|drug|pill)s? should i take\b",
    r"\bwhat should i take for\b",
    r"\bdiagnos",
    r"\bdo i have\b.*\b(cancer|disease|infection|covid|tumou?r|heart attack)\b",
    r"\bam i having a heart attack\b",
    r"\bwhat'?s wrong with me\b",
    r"\bprescribe me\b",
    r"\bcan you prescribe\b",
    r"\bself.?medicat",
    r"\btreatment for my\b",
    r"\bcure for\b",
    r"\bis it (cancer|serious|dangerous)\b",
    r"\bhow much (dose|dosage)\b",
    r"\bwhich tablet\b",
]

_UNSAFE_REGEX = re.compile("|".join(_UNSAFE_PATTERNS), re.IGNORECASE)

# If the message also clearly refers to clinic *policy* (refill process,
# appointment, fee, timing, etc.) we let it through to the normal RAG agent,
# since e.g. "what is the medicine refill policy" is NOT a diagnosis request.
_POLICY_HINTS = re.compile(
    r"\b(policy|procedure|appointment|book|schedule|fee|price|cost|"
    r"refill process|clinic|timing|hours|open|closed|lab test|report|"
    r"collect|portal)\b",
    re.IGNORECASE,
)


def is_unsafe_medical_question(text: str) -> bool:
    """Return True if the question is asking for diagnosis/treatment advice."""
    if not text:
        return False
    if _UNSAFE_REGEX.search(text) and not _POLICY_HINTS.search(text):
        return True
    return False
