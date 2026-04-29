from __future__ import annotations

import re


YES_PATTERNS = [
    r"\byes\b",
    r"\bis a dependent\b",
    r"\bqualifies as a dependent\b",
]

NO_PATTERNS = [
    r"\bno\b",
    r"\bis not a dependent\b",
    r"\bdoes not qualify as a dependent\b",
]


def normalize_text(text):
    return " ".join(text.lower().split())


def classify_model_verdict(text):
    normalized = normalize_text(text)

    yes_hit = any(re.search(pattern, normalized) for pattern in YES_PATTERNS)
    no_hit = any(re.search(pattern, normalized) for pattern in NO_PATTERNS)

    if yes_hit and not no_hit:
        return "Yes"
    if no_hit and not yes_hit:
        return "No"
    return "Unclear"
