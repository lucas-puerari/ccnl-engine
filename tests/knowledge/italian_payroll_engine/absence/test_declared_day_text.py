"""Whole unpaid days in agreements that do not state a daily quota."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.day.results import DECLARED_DAILY_QUOTA
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_FRIDAY = date(2026, 3, 13)
_MONDAY = date(2026, 3, 16)
_CLERK = WorkerCategory.IMPIEGATO
_MANAGER = WorkerCategory.DIRIGENTE
# Monthly cash pay divided by 30, once for Friday or four times through Monday.
_CASES = {
    "istruzione-ricerca-aran": (
        "DOCENTE_SECONDARIA",
        _CLERK,
        "2310.69",
        "77.02",
        "308.09",
    ),
    "afam-aran": ("ASSISTENTE", _CLERK, "1862.46", "62.08", "248.33"),
    "universita-aran": ("COLLABORATORE", _CLERK, "2132.25", "71.08", "284.30"),
    "universita-tecnologi-aran": ("TECNOLOGO", _CLERK, "2878.15", "95.94", "383.75"),
    "enti-ricerca-aran": ("VI", _CLERK, "2170.13", "72.34", "289.35"),
    "forze-polizia-ordinamento-civile": (
        "AGENTE",
        _CLERK,
        "2419.05",
        "80.64",
        "322.54",
    ),
    "dirigenza-istruzione-ricerca-aran": (
        "SECONDA_FASCIA",
        _MANAGER,
        "5001.61",
        "166.72",
        "666.88",
    ),
    "dirigenza-funzioni-centrali-aran": (
        "SECONDA_FASCIA",
        _MANAGER,
        "5001.62",
        "166.72",
        "666.88",
    ),
}


@pytest.mark.parametrize("slug", _CASES)
@pytest.mark.parametrize("days", [1, 4], ids=["friday", "through_monday"])
def test_stated_days_deduct_thirtieths(slug: str, days: int) -> None:
    """The weekend is charged only when it is included in the stated absence."""
    level, category, base, friday, span = _CASES[slug]
    result = commercio_run(
        AbsenceEvent(
            _FRIDAY,
            Decimal(8 * days),
            working_days=days,
            end_date=_MONDAY if days == 4 else None,
        ),
        ccnl_id=slug,
        level_code=level,
        category=category,
    )
    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert decision.amount == -Decimal(span if days == 4 else friday)
    assert decision.inputs["declared_daily_base"] == Decimal(base)
    (notice,) = (i for i in result.issues if i.capability == "absence")
    assert notice == DECLARED_DAILY_QUOTA
    assert not notice.blocks
    assert "does not state the daily quota" in notice.message
    assert "1/30 of the monthly pay as a declared reading" in notice.message
    assert "another hourly or daily rate" in notice.message


def test_caller_rate_wins_without_notice() -> None:
    """The caller's EUR 12/hour for 8 hours still deducts EUR 96."""
    result = commercio_run(
        AbsenceEvent(_FRIDAY, Decimal(8), working_days=1, hourly_rate=Decimal(12)),
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=_CLERK,
    )
    assert result.unpaid_absence_deduction == Decimal(96)
    assert DECLARED_DAILY_QUOTA not in result.issues


def test_separate_days_raise_one_notice() -> None:
    """Two separate absences do not charge intervening days or repeat the notice."""
    result = commercio_run(
        AbsenceEvent(_FRIDAY, Decimal(8), working_days=1),
        AbsenceEvent(_MONDAY, Decimal(8), working_days=1),
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=_CLERK,
    )
    assert result.unpaid_absence_deduction == Decimal("124.16")
    assert result.issues.count(DECLARED_DAILY_QUOTA) == 1


def test_local_management_still_needs_a_rate() -> None:
    """There is no declared reading for local management."""
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        commercio_run(
            AbsenceEvent(_FRIDAY, Decimal(8), working_days=1),
            ccnl_id="dirigenza-funzioni-locali-aran",
            level_code="DIRIGENTE",
            category=_MANAGER,
        )
