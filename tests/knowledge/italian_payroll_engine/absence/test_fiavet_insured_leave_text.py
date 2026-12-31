"""Fiavet paid protected absences as amended in the 2024 renewal.

Art. 175, PDF p. 37: five months to "cento per cento della retribuzione
giornaliera netta"; Art. 174(2)(b), PDF p. 31, applies the same contract
terms to the father's alternative leave. Holidays of the 2019 Art. 121
(p. 50) are included in the monthly top-up, not a second payment.
The gender-violence clause, renewal PDF p. 9, adds "ulteriori tre mesi"
paid by the employer and preserves the 14th month as well as other accruals.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    MaternityLeaveEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census(_AGREEMENT)


def _maternity(month: int) -> PeriodResult:
    event = MaternityLeaveEvent(
        date(2026, 1, 1),
        date(2026, 6, 9),
        maternity_base_pay=InpsSicknessBase(Decimal(1300), Decimal(0)),
    )
    return run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        events=(event,),
        employment={"category": WorkerCategory.IMPIEGATO},
    )


def _paid(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def test_five_calendar_months_are_topped_up_for_maternity_or_alternative_paternity() -> (
    None
):
    """May: 1300 x 14 / 360 x 31 x .8 = 1253.78; gross it up and add 251.36."""
    may = _maternity(5)
    assert _paid(may, "maternity_item") == [Decimal("1253.78")]
    assert _paid(may, "absence_integration_item") == [Decimal("251.36")]
    assert _paid(_maternity(6), "absence_integration_item") == []


def test_maternity_top_up_covers_named_holidays_with_the_month() -> None:
    """April includes Easter Monday and April 25; 1213.33 grossed up leaves 296.18."""
    april = _maternity(4)
    assert _paid(april, "maternity_item") == [Decimal("1213.33")]
    assert _paid(april, "absence_integration_item") == [Decimal("296.18")]


@pytest.mark.parametrize(
    ("before", "inps", "employer"),
    [
        ("0", [Decimal("127.61")], []),
        ("89.5", [Decimal("31.90")], [Decimal("94.65")]),
        ("90", [], [Decimal("126.21")]),
    ],
    ids=["inps", "split", "employer"],
)
def test_extended_protection_leave_pays_and_preserves_accruals(
    before: str, inps: list[Decimal], employer: list[Decimal]
) -> None:
    """March: INPS daily 1640.69 x 14 / 360; employer daily 1640.69 / 26."""
    event = GenderViolenceLeaveEvent(
        days=(date(2026, 3, 2), date(2026, 3, 3)),
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("1640.69"), Decimal(0)),
    )
    result = run("regular", 3, ccnl=_AGREEMENT, events=(event,))
    plain = run("regular", 3, ccnl=_AGREEMENT)
    assert _paid(result, "maternity_item") == inps
    assert _paid(result, "absence_integration_item") == employer
    assert _paid(result, "absence_deduction") == [Decimal("126.21")]
    assert result.leave_balances == plain.leave_balances
    assert (
        result.closing_state.accrual.extra_month_windows
        == plain.closing_state.accrual.extra_month_windows
    )
    (tfr,) = _paid(result, "tfr_accrual_item")
    (plain_tfr,) = _paid(plain, "tfr_accrual_item")
    insured_days = min(Decimal(2), Decimal(90) - Decimal(before))
    smaller_offset = insured_days * Decimal("1640.69") / 26 * Decimal("0.005")
    assert abs(tfr - plain_tfr - smaller_offset) <= Decimal("0.01")
