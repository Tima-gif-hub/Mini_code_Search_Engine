from __future__ import annotations

from html import escape
from typing import Iterable

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name, TextLexer

from app.search.utils import highlight_terms


def render_code_snippet(code: str, language: str | None, terms: Iterable[str]) -> str:
    lexer = TextLexer()
    if language:
        try:
            lexer = get_lexer_by_name(language)
        except Exception:
            lexer = TextLexer()
    formatter = HtmlFormatter(nowrap=True, noclasses=True)
    highlighted = highlight(code, lexer, formatter)
    return highlight_terms(highlighted, terms, escape_html=False)


def render_text(text: str, terms: Iterable[str]) -> str:
    return highlight_terms(text or "", terms)
