"""Fiavet part-time hours on a March 2026 level-four payslip.

2019 pp. 36-37, art. 77: "proporzionalità all'entità della prestazione".
2024 renewal PDF p. 21 art. 78(5): "maggiorazione percentuale del trenta
per cento" settles extra months, holiday pay and severance.
2019 p. 38 art. 81(6)-(7): "maggiorazione dell'1,5%" on moved hours and
"30% + 1,5%" on added hours. Art. 82: annual allowance of at least EUR 120
instead of the 1.5%, "da corrispondere per quote mensili".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.elastic_allowance.rules import ALLOWANCE_CODE
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _require_review(code: str, rate: str) -> None:
    """Check the draft rate; posting only opens after an independent review."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.time_supplements is not None
    band = next(b for b in work.time_supplements.overtime_bands if b.code == code)
    assert band.rate.value_at(date(2026, 3, 10)) == Decimal(rate)
    if band.provenance is None or band.provenance.status != "verified":
        pytest.skip(f"Fiavet band {code} awaits independent review")


def _run(*events: OvertimeEvent, agreed: bool = False) -> PeriodResult:
    return run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=events,
        employment={
            "weekly_hours": WeeklyHours(Decimal(20)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "elastic_clause_allowance": Decimal(120) if agreed else None,
        },
    )


def test_the_monthly_minimum_is_proportional_to_hours() -> None:
    """1640.69 x 20 / 40 = 820.35 after rounding the part-time minimum."""
    assert amount(_run(), "base_salary_2026-03-regular") == Decimal("820.35")


@pytest.mark.parametrize(
    ("kind", "code", "rate", "expected"),
    [
        (OvertimeKind.SUPPLEMENTARY, "PT_SUPPLEMENTARY", "0.30", "24.80"),
        (OvertimeKind.ELASTIC_PLACEMENT, "PT_ELASTIC_MOVED", "0.015", "0.29"),
        (OvertimeKind.ELASTIC_INCREASE, "PT_ELASTIC_ADDED", "0.315", "25.09"),
    ],
    ids=["supplementary", "moved", "added"],
)
def test_part_time_hours_pay_the_contractual_premium(
    kind: OvertimeKind, code: str, rate: str, expected: str
) -> None:
    """Two hours at 1640.69 / 172 times 1.30, .015, and 1.315 respectively."""
    _require_review(code, rate)
    event = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind)
    result = _run(event)
    assert amount(result, "_evt0") == Decimal(expected)
    assert amount(result, "tfr_2026-03-regular") == amount(
        _run(), "tfr_2026-03-regular"
    )
    assert result.closing_state.accrual.extra_month_windows == (
        _run().closing_state.accrual.extra_month_windows
    )


def test_elastic_allowance_pays_a_monthly_twelfth() -> None:
    """An agreement for 120 pays 120 / 12 = 10.00 on half time."""
    assert [
        i.amount
        for i in _run(agreed=True).pay_items
        if getattr(i, "allowance_code", None) == ALLOWANCE_CODE
    ] == [Decimal("10.00")]


@pytest.mark.parametrize(
    ("kind", "expected"),
    [(OvertimeKind.ELASTIC_PLACEMENT, "0"), (OvertimeKind.ELASTIC_INCREASE, "24.80")],
    ids=["moved", "added"],
)
def test_elastic_allowance_replaces_only_the_one_and_a_half_percent(
    kind: OvertimeKind, expected: str
) -> None:
    """120 / 12 = 10.00 on half time; added hours retain 30%, moved ones zero."""
    if kind is OvertimeKind.ELASTIC_PLACEMENT:
        _require_review("PT_ELASTIC_MOVED", "0.015")
    else:
        _require_review("PT_ELASTIC_ADDED", "0.315")
    event = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind)
    items = _run(event, agreed=True).pay_items
    assert [
        i.amount for i in items if getattr(i, "allowance_code", None) == ALLOWANCE_CODE
    ] == [Decimal("10.00")]
    assert sum(
        (i.amount for i in items if i.item_id.endswith("_evt0")), Decimal(0)
    ) == Decimal(expected)


@pytest.mark.parametrize(
    "kind",
    [OvertimeKind.MULTIWEEK, OvertimeKind.MULTIWEEK_SATURDAY],
    ids=["weekday", "saturday"],
)
def test_hours_within_the_multiweek_programme_have_no_premium(
    kind: OvertimeKind,
) -> None:
    """2019 p. 46 art. 110(4): eight programme hours add EUR 0 to EUR 1640.69."""
    _require_review("MULTIWEEK_PROGRAMME", "0")
    programme = OvertimeEvent(date(2026, 3, 14), Decimal(8), kind=kind)
    result = run("regular", 3, ccnl=_AGREEMENT, events=(programme,))
    assert result.period_gross == Decimal("1640.69")


def test_hours_beyond_the_multiweek_programme_are_overtime() -> None:
    """2019 p. 47 art. 110(8): two over the programme, 1640.69 / 172 x 2 x 1.30."""
    _require_review("MULTIWEEK_PROGRAMME", "0")
    programme = OvertimeEvent(
        date(2026, 3, 14), Decimal(8), kind=OvertimeKind.MULTIWEEK
    )
    excess = OvertimeEvent(date(2026, 3, 14), Decimal(2))
    result = run("regular", 3, ccnl=_AGREEMENT, events=(programme, excess))
    assert result.period_gross == Decimal("1665.49")
    assert amount(result, "_evt1") == Decimal("24.80")
