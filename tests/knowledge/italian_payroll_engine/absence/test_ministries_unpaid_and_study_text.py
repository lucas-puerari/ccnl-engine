"""Funzioni Centrali: unpaid absences, paid study hours and medical hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_DAY = date(2026, 3, 2)
_REVENUE = frozenset({"administration_revenue_agency"})


@pytest.mark.parametrize(
    ("hours", "days", "reason", "off"),
    [
        pytest.param("7.2", 1, None, "89.89", id="day"),
        pytest.param("2", None, "unpaid_leave", "34.57", id="late-hours"),
        pytest.param("7.2", None, "unpaid_leave", "89.89", id="hours-of-a-day"),
        pytest.param("2", None, "strike", "28.56", id="strike-hours"),
        pytest.param("7.2", 1, "strike", "74.27", id="strike-day"),
    ],
)
def test_administration_allowance_in_an_unpaid_absence(
    hours: str, days: int | None, reason: str | None, off: str
) -> None:
    """A Funzionario of the Revenue Agency: 2227.99 and 468.61 a month.

    c209278 art. 29(4), p. 46: 2696.60 / 30 = 89.89 a day. c84769 art. 24(2),
    p. 30: unrecovered late hours also reduce accessory pay, 2696.60 / 156 x 2
    = 34.57. The hours of one date take a day at most: 124.46 is held to 89.89.
    Art. 81(1), p. 93: a strike leaves it out, 2227.99 / 156 x 2 = 28.56 and
    2227.99 / 30 = 74.27 for the whole day.
    """
    result = commercio_run(
        AbsenceEvent(
            _DAY,
            Decimal(hours),
            end_date=None if days is None else _DAY,
            working_days=days,
            no_pay_due=False,
            suspends_accrual=False,
            reason=reason,
        ),
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        roles=_REVENUE,
    )
    (item,) = [i for i in result.pay_items if i.kind == "absence_deduction"]
    assert item.amount == Decimal(off)


def test_precautionary_suspension_keeps_the_pay() -> None:
    """c84769 art. 63(1), p. 78: thirty days "con conservazione della retribuzione"."""
    reason = "paid_precautionary_suspension"
    event = AbsenceEvent(_DAY, Decimal(72), end_date=date(2026, 3, 13), reason=reason)
    result = commercio_run(event, ccnl_id=_CCNL, level_code="ASSISTENTI")
    assert sum(i.amount for i in result.pay_items if "_evt0" in i.item_id) == 0
    longer = AbsenceEvent(
        date(2026, 3, 1), Decimal(158), end_date=date(2026, 3, 31), reason=reason
    )
    with pytest.raises(InvalidInputError, match="30"):
        commercio_run(longer, ccnl_id=_CCNL, level_code="ASSISTENTI")


def _study(hours: int, before: int, *, fixed_term: bool = False) -> Decimal:
    """Run a month with approved study hours, in a term to June if asked.

    Returns:
        The pay of the month.
    """
    event = StudyPermitEvent(
        _DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(hours), Decimal(before)
    )
    term = FixedTerm(term_ends_on=date(2026, 6, 30))
    hired = date(2026 if fixed_term else 2020, 1, 1)
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        contract_type=term if fixed_term else Permanent(),
        employment_period=EmploymentPeriod(hired),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "base_salary_earning"),
        Decimal(0),
    )


def test_study_hours_stop_at_150_a_year() -> None:
    """c209278 art. 26(1), p. 41: the pay stays 1834.56 up to the 150th hour."""
    assert _study(1, 149) == Decimal("1834.56")
    with pytest.raises(InvalidInputError, match="of the 150"):
        _study(1, 150)


def test_study_hours_of_a_fixed_term() -> None:
    """Art. 26(2), p. 41: January to June is 181 days, 150 x 181/365 = 74.38."""
    assert _study(4, 70, fixed_term=True) == Decimal("1834.56")
    with pytest.raises(InvalidInputError, match="hours of right_to_study"):
        _study(5, 70, fixed_term=True)


@pytest.mark.parametrize(
    "day",
    [pytest.param(_DAY, id="earlier"), pytest.param(date(2026, 9, 2), id="express")],
)
def test_part_time_study_ceiling(day: date) -> None:
    """2022-2024 art. 26(1), p. 41: 150 h x 18/36 = 75 h, paid.

    2019-2021 art. 33(9), p. 44, prorates absences (declared study reading);
    2025-2027 art. 29(9)(b) and (10)(b), p. 42, expressly prorates hourly ones.
    Half of 1,834.56 is 917.28; the last eligible hour does not reduce it.
    """

    def run(before: int) -> Decimal:
        result = commercio_run(
            StudyPermitEvent(
                day, StudyPermitKind.RIGHT_TO_STUDY, Decimal(1), Decimal(before)
            ),
            month=day.month,
            ccnl_id=_CCNL,
            level_code="ASSISTENTI",
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
        )
        (base,) = [
            item.amount
            for item in result.pay_items
            if item.kind == "base_salary_earning"
        ]
        return base

    assert run(74) == Decimal("917.28")
    with pytest.raises(InvalidInputError, match="of the 75"):
        run(75)


def test_medical_hours_keep_the_whole_pay() -> None:
    """c246097 art. 27(5), p. 38: ten more paid hours for a serious illness.

    7.2 hours of (1834.56 + 317.95) / 156 = 13.80 are 99.35, taken off and
    paid back. Art. 23(6), p. 33, cuts accessory pay for whole days only.
    """
    hours = (LeaveHours(date(2026, 9, 10), Decimal("7.2")),)
    result = commercio_run(
        DisabilityPermitEvent((), hours, InsuredPermitKind.MEDICAL),
        month=9,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        roles=_REVENUE,
    )
    amounts = {i.kind: i.amount for i in result.pay_items if "_evt0" in i.item_id}
    assert amounts == {
        "absence_deduction": Decimal("99.35"),
        "absence_integration_item": Decimal("99.35"),
    }
