"""The bundled accrual rules quote the signed clause they are read from.

A CCNL stores ``parameters.accrual_rule`` only with the verbatim clause of
the signed text: the quote must state the threshold in days and the
comparison the rule encodes ("superiore a 15 giorni" is ``more_than``;
"pari o superiore", "superiore o uguale", "raggiungono o superano", "non
inferiore" or "almeno" is ``at_least``; "l'eventuale frazione", any fraction,
is ``at_least`` 1 day).  A clause that accrues days names them instead
(twenty-sixths, 365ths, 360ths), or
accrues whole months only ("mesi interi").
"""

from __future__ import annotations

import importlib.resources
import re

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.models import AccrualComparison

_FILES = sorted(
    entry.name.removesuffix(".json")
    for entry in importlib.resources
    .files("italian_payroll_engine.knowledge")
    .joinpath("agreement")
    .iterdir()
    if entry.name.endswith(".json")
)
_WITH_RULE = [name for name in _FILES if load_ccnl(name).parameters.accrual_rule]
_AT_LEAST = re.compile(
    r"pari o superior|uguale o superior|superior[ei] o ugual|raggiung\w* o super"
    r"|non inferior|almeno",
    re.IGNORECASE,
)
_MORE_THAN = re.compile(r"superior[ei]\s+a|superino", re.IGNORECASE)
#: How a clause states its threshold: in days, in weeks, or any fraction.
_THRESHOLDS = {
    1: r"eventuale frazione",
    14: r"\b(14|quattordici)\)?\s+giorni|\b(2|due) settimane",
    15: r"\b(15|quindici)\)?\s+giorni",
}
#: The words of a clause that accrues days instead of comparing a threshold.
_DAY_BASED = {
    AccrualComparison.WORKING_DAYS_26: r"ventiseiesim|26mi",
    AccrualComparison.DAYS_365: r"trecentosessantacinquesim|365esim",
    AccrualComparison.DAYS_360: r"trecentosessantesim|360esim",
    AccrualComparison.SERVICE_DAYS_365: r"365esim|trecentosessantacinquesim",
    AccrualComparison.CUMULATED_FRACTIONS: r"frazioni di mese saranno cumulate",
    AccrualComparison.WEEKDAYS_SHARE: r"proporzional\w* alle ore",
    AccrualComparison.WHOLE_MONTH: r"mesi interi",
}


def test_some_ccnl_carries_the_clause() -> None:
    """The bundle holds at least one sourced accrual rule."""
    assert _WITH_RULE


def _by_decision(name: str) -> bool:
    """Return whether the rule of ``name`` is a maintainer decision.

    Returns:
        ``True`` for a rule decided where the text is silent, with no quote.
    """
    rule = load_ccnl(name).parameters.accrual_rule
    assert rule is not None
    return "maintainer decision of" in (rule.provenance.transformation or "")


def _quote_errors(name: str) -> list[str]:
    """Return how the quote of the accrual rule of ``name`` fails its rule.

    Returns:
        One message per failed check, empty when the quote matches.
    """
    rule = load_ccnl(name).parameters.accrual_rule
    assert rule is not None
    location = rule.provenance.location
    if location is None or not location.section:
        return ["no location section"]
    errors = [] if location.source_document.url.startswith("http") else ["no url"]
    quote = " ".join((location.quote or "").split())
    if rule.min_days is None:
        if not re.search(_DAY_BASED[rule.comparison], quote, re.IGNORECASE):
            errors.append(f"no {rule.comparison} wording: {quote}")
        return errors
    days = _THRESHOLDS.get(rule.min_days, rf"\b{rule.min_days}\)?\s+giorni")
    if not re.search(days, quote, re.IGNORECASE):
        errors.append(f"no threshold {rule.min_days}: {quote}")
    if rule.comparison is AccrualComparison.AT_LEAST:
        if not (_AT_LEAST.search(quote) or rule.min_days == 1):
            errors.append(f"no at_least wording: {quote}")
    elif not _MORE_THAN.search(quote) or _AT_LEAST.search(quote):
        errors.append(f"no more_than wording: {quote}")
    return errors


def test_quote_states_threshold_and_comparison() -> None:
    """The quote names the days and the comparison of the stored rule."""
    quoted = [name for name in _WITH_RULE if not _by_decision(name)]
    wrong = {name: errors for name in quoted if (errors := _quote_errors(name))}
    assert wrong == {}
