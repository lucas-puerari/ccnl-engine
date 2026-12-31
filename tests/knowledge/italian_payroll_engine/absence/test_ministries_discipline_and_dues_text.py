"""Discipline and written union delegation for an Assistenti worker in 2026."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DisciplinaryFineEvent,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_LEVEL = "ASSISTENTI"
_DAY = date(2026, 3, 10)
_WEEK = WeeklyHours(Decimal(36))


def test_fine_is_capped_at_four_ordinary_hours() -> None:
    """c151362 art. 43(3) p. 55: the EUR 100 fine falls to 1834.56 / 156 x 4 = 47.04."""
    result = commercio_run(
        DisciplinaryFineEvent(_DAY, Decimal(100)), ccnl_id=_CCNL, level_code=_LEVEL
    )
    decision = next(d for d in result.decisions if d.capability == "disciplinary_fine")
    assert decision.amount == Decimal("47.04")
    assert any(i.code == "disciplinary_fine_above_cap" for i in result.issues)


@pytest.mark.parametrize(
    ("month", "expected"),
    [
        pytest.param(2, 0, id="before-delegation-starts"),
        pytest.param(3, 17, id="effective-month"),
    ],
)
def test_union_dues_start_the_month_after_written_delegation(
    month: int, expected: int
) -> None:
    """c84769 art. 11 p. 17: February delegation activates EUR 17 on March 1."""
    result = commercio_run(
        month=month,
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        union_dues_from=date(2026, 3, 1),
        union_dues_amount=Decimal(17),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal("1834.56")
    assert sum(
        e.amount
        for e in result.ledger_entries
        if e.source_item_id.startswith("union_dues_")
    ) == Decimal(expected)


def test_custodial_suspension_replaces_pay_with_half_tabellare_and_benefits() -> None:
    """c84769 art. 64(1,7) pp. 78-79: 1834.56 / 2 + 60 RIA + 40 = 1017.28."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=Decimal(60),
        ),
        BonusEvent(_DAY, Decimal(40), kind="family_allowance"),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        weekly_hours=_WEEK,
        full_time_weekly_hours=_WEEK,
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal("1017.28")
    assert any(
        i.kind == "family_allowance_earning" and i.amount == 40
        for i in result.pay_items
    )


@pytest.mark.parametrize(
    ("end_day", "deduction"),
    [
        pytest.param(10, "611.52", id="ten-days"),
        pytest.param(11, "672.67", id="eleven-days"),
    ],
)
def test_ordered_disciplinary_suspension_deducts_the_days(
    end_day: int, deduction: str
) -> None:
    """c151362 art. 43(4,8) pp. 56-57: 1834.56 / 30 x 10 = 611.52 or x 11 = 672.67."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(72),
            end_date=date(2026, 3, end_day),
            working_days=end_day,
            no_pay_due=True,
            reason=DISCIPLINARY_SUSPENSION,
        ),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        weekly_hours=_WEEK,
        full_time_weekly_hours=_WEEK,
    )
    assert result.unpaid_absence_deduction == Decimal(deduction)
