"""Italian amounts, dates and states shared by the contract pages."""

from __future__ import annotations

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

#: State of the verification in words, by readiness.
READINESS: Final[dict[str, str]] = {
    "draft": "📝 Bozza",
    "ai_verified": "🤖 Verificato da AI",
    "human_verified": "🧑 Verificato da una persona",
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


def cell(text: str) -> str:
    """Return a text that fits in one cell of a Markdown table.

    Returns:
        The text on one line, with its pipes escaped.
    """
    return " ".join(text.split()).replace("|", "\\|")
