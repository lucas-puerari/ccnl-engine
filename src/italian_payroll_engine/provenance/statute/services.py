"""Concordance for income tax references emitted by the engine."""

from __future__ import annotations

import re
from importlib.resources import files

from italian_payroll_engine.provenance.statute.rules import INCOME_TAX_CODE_FROM

__all__ = ["income_tax_citation"]

_LEGACY = re.compile(
    r"\b(?P<prefix>TUIR )?(?P<article>art\.) "
    r"(?P<reference>\d+(?:-[a-z]+)?(?: (?:co?\.) [\d.]+(?:-[a-z]+)?"
    r"(?: lett\. [a-z]+\)?(?: and [a-z]+)?)?)?)"
    r"(?(prefix)| TUIR\b)",
    re.IGNORECASE,
)
_CONCORDANCE = dict(
    line.split("\t", 1)
    for line in files("italian_payroll_engine.knowledge")
    .joinpath("irpef", "citations.tsv")
    .read_text(encoding="utf-8")
    .splitlines()
)


def income_tax_citation(text: str, payment_year: int) -> str:
    """Update known legacy references, leaving source notes and unknowns intact.

    Call only on engine-authored display text, not on verbatim quotations.

    Returns:
        The text with the references updated from the first payment year.
    """
    if payment_year < INCOME_TAX_CODE_FROM:
        return text
    for match in reversed(list(_LEGACY.finditer(text))):
        reference = match["reference"].lower().replace(" co. ", " c. ")
        if reference in _CONCORDANCE:
            start, end = match.span()
            updated = _CONCORDANCE[reference]
            citation = f"{match['article']} {updated} D.Lgs. 117/2026"
            text = text[:start] + citation + text[end:]
    return text
