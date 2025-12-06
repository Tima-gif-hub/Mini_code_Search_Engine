from __future__ import annotations

import re
from html import escape
from typing import Iterable


def simple_tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[\\w']+", text.lower())
    return tokens


def highlight_terms(text: str, terms: Iterable[str], escape_html: bool = True) -> str:
    base = escape(text) if escape_html else text
    pattern = "|".join(re.escape(term) for term in set(t for t in terms if t))
    if not pattern:
        return base
    regex = re.compile(pattern, re.IGNORECASE)
    return regex.sub(lambda m: f"<mark>{m.group(0)}</mark>", base)
