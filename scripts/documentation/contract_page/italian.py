"""Italian amounts, dates and states shared by the contract pages."""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Final

_MONTHS: Final = (
    "gennaio",
    "febbraio",
    "marzo",
    "aprile",
    "maggio",
    "giugno",
    "luglio",
    "agosto",
    "settembre",
    "ottobre",
    "novembre",
    "dicembre",
)

#: Who verified a CCNL, by readiness: every use has "Verifica" beside or above it.
READINESS: Final[dict[str, str]] = {
    "draft": "📝 Bozza",
    "ai_verified": "🤖 AI",
    "human_verified": "🧑 Persona",
}


def number(value: Decimal | int, decimals: int = 0) -> str:
    """Return a number with the Italian separators.

    Returns:
        ``1.292,46`` for a value with two decimals.
    """
    return f"{value:,.{decimals}f}".translate(str.maketrans(",.", ".,"))


def euro(amount: str | None) -> str:
    """Return an amount in euros.

    Returns:
        ``1.292,46 €``; ``-`` when the data hold no amount.
    """
    if amount is None:
        return "-"
    try:
        return f"{number(Decimal(amount), 2)} €"
    except InvalidOperation:
        return amount


def day(iso: str | None) -> str:
    """Return a date in words.

    Returns:
        ``1° novembre 2026``; ``-`` when the data hold no date.
    """
    if not iso:
        return "-"
    value = date.fromisoformat(iso)
    first = "1°" if value.day == 1 else str(value.day)
    return f"{first} {_MONTHS[value.month - 1]} {value.year}"


def month(iso: str | None) -> str:
    """Return the month of a date on one line, for narrow columns.

    Returns:
        ``marzo 2024``; ``-`` when the data hold no date.
    """
    if not iso:
        return "-"
    value = date.fromisoformat(iso)
    return f"{_MONTHS[value.month - 1]}&nbsp;{value.year}"


def collapsed(title: str, lines: list[str], kind: str = "note") -> list[str]:
    """Return lines inside a closed block that the reader opens by its title.

    Returns:
        The block, its content indented, then a blank line.
    """
    body = [f"    {line}".rstrip() for line in lines]
    while body and not body[-1]:
        body.pop()
    return [f'??? {kind} "{title}"', *body, ""]


def cell(text: str) -> str:
    """Return a text that fits in one cell of a Markdown table.

    Returns:
        The text on one line, with its pipes escaped.
    """
    return " ".join(text.split()).replace("|", "\\|")


_ENGLISH_MONTHS: Final = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_ENGLISH_DATE: Final = re.compile(
    rf"(?:\b(of|from|to) )?\b(\d{{1,2}}) ({'|'.join(_ENGLISH_MONTHS)}) (\d{{4}})\b"
)
_JOIN: Final = {"of": "del ", "from": "dal ", "to": "al ", None: ""}
#: Words the maintainers of the data write around an article.
_WORDS: Final = (
    (r"\bsigned PDF\b", "PDF"),
    (r"\b(?:the )?renewal\b", "rinnovo"),
    (r"\bRenewal\b", "Rinnovo"),
    (r"\b[Aa]nnexed\b", "allegato"),
    (r"\b[Aa]nnex(?:es)?\b", "Allegato"),
    (r"\baccord\b", "accordo"),
    (r"\bTable\b", "Tabella"),
    (r"\btable\b", "tabella"),
    (r"\btables\b", "tabelle"),
    (r"\bnote\b", "nota"),
    (r"\brule\b", "norma"),
    (r"\band\b", "e"),
)
_ENGLISH: Final = re.compile(
    r"\b(?:the|of|with|from|for|by|on|during|after|within|under|over|not|only"
    r"|pay|worker|workers|office|days|months|years|hours|first|second)\b"
)
_REFERENCE: Final = re.compile(
    r"^(?:\d{4} )?(?:Artt?\. ?|Allegato |Rinnovo artt?\. )\d+[\w-]*"
    r"(?: (?:bis|ter|quater)\b)?(?:\(\d+\))?"
)


def article(section: str) -> str:
    """Return the article of a source in Italian.

    The data name it in the words of their maintainers, partly English.  A
    whole English sentence leaves the article it starts with.

    Returns:
        ``Art. 50 (rinnovo del 28 maggio 2026, p. 29)``.
    """

    def _date(match: re.Match[str]) -> str:
        join, number_, name, year = match.groups()
        first = "1°" if number_ == "1" else number_
        joined = _JOIN[join]
        if first.startswith(("8", "11")) and joined:
            joined = f"{joined[:-2]}ll'" if joined != "al " else "all'"
        return f"{joined}{first} {_MONTHS[_ENGLISH_MONTHS.index(name)]} {year}"

    text = _ENGLISH_DATE.sub(_date, cell(section))
    for pattern, word in _WORDS:
        text = re.sub(pattern, word, text)
    if _ENGLISH.search(text) and (found := _REFERENCE.match(text)):
        return found.group()
    return text
