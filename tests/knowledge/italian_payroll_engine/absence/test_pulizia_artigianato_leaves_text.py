"""Pulizia artigianato: the leaves of parents, of a marriage and of violence.

Renewal of 27 October 2022:

- p. 13: the maternity at the 80% of INPS, no share of the employer; ten days
  of the father at 100%;
- pp. 14-15: the parental leave at the 30% of INPS, which cuts neither the
  ferie, nor the rests, nor the extra months;
- p. 16: 25 April, 1 May and 4 November reach 100% of the daily pay in them all;
- pp. 16-17: fifteen working days for a marriage, at the pay, "per conto
  dell'istituto Nazionale della Previdenza Sociale".

Renewal of 17 December 2025, art. 12 bis (pp. 2-3): after the 90 working days of
the law, three months at "70% della retribuzione globale mensile", which "non ha
effetti sugli istituti indiretti e differiti".

By hand, level 5 with three increments, 1,444.26 a month and 1,469.26 from
November 2026: a day is 55.5485 and 56.5100, an INPS day x 13 / 12 / 30 =
52.1538 and 53.0566.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_BASE = InpsSicknessBase(Decimal("1444.26"), Decimal(0))


def _run(*events: WorkEvent, month: int = 3, level: str = "5") -> PeriodResult:
    return commercio_run(
        *events,
        month=month,
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code=level,
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _money(paid: dict[str, str]) -> dict[str, Decimal]:
    return {k: Decimal(v) for k, v in paid.items()}


def _accrued(result: PeriodResult) -> tuple[list[Decimal], list[Decimal]]:
    return (
        [m.months for m in result.extra_months],
        [round(b.accrued, 2) for b in result.leave_balances],
    )


@pytest.mark.parametrize(
    ("month", "paid"),
    [
        (3, {"abs": "1444.26", "inps": "1293.42"}),
        (4, {"abs": "1444.26", "inps": "1251.69", "intg": "13.83"}),
        (11, {"abs": "1469.26", "inps": "1273.36", "intg": "14.06"}),
    ],
    ids=["no-named-holiday", "25-april", "4-november"],
)
def test_the_month_of_maternity(month: int, paid: dict[str, str]) -> None:
    """80% of the INPS day; on a named holiday 55.55 - 41.72 = 13.83."""
    last = date(2026, month, monthrange(2026, month)[1])
    result = _run(MaternityLeaveEvent(last.replace(day=1), last, _BASE), month=month)

    assert _items(result) == _money(paid)
    assert _accrued(result) == _accrued(_run(month=month))


@pytest.mark.parametrize(
    ("month", "paid"),
    [
        (4, {"abs": "1444.26", "inps": "469.38", "intg": "39.90"}),
        (6, {"abs": "1444.26", "inps": "469.38"}),
    ],
    ids=["25-april", "no-named-holiday"],
)
def test_the_month_of_parental_leave(month: int, paid: dict[str, str]) -> None:
    """The fourth month at 30%: on 25 April 55.55 - 15.65 = 39.90."""
    last = date(2026, month, monthrange(2026, month)[1])
    leave = ParentalLeaveEvent(
        last.replace(day=1),
        last,
        date(2025, 6, 1),
        ParentalLeaveTaken(90, 90, 0),
        single_parent=False,
        parental_base_pay=_BASE,
    )
    result = _run(leave, month=month)

    assert _items(result) == _money(paid)
    assert _accrued(result) == _accrued(_run(month=month))


@pytest.mark.parametrize(
    ("taken", "income", "inps"),
    [
        (ParentalLeaveTaken(0, 0, 0), None, "1251.69"),
        (ParentalLeaveTaken(90, 90, 90), Decimal(15000), "469.38"),
        (ParentalLeaveTaken(90, 90, 90), Decimal(25000), "0"),
    ],
    ids=["first-month-80", "past-nine-months", "past-them-with-more-income"],
)
def test_the_other_months_of_parental_leave(
    taken: ParentalLeaveTaken, income: Decimal | None, inps: str
) -> None:
    """June: thirty INPS days of 52.1538, at the 80% of the law or at 30%.

    Past the nine months (p. 15) only under two and a half times the trattamento
    minimo of INPS.
    """
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2025, 6, 1),
        taken,
        single_parent=False,
        parental_base_pay=_BASE,
        individual_income=income,
    )

    assert _items(_run(leave, month=6)).get("inps", Decimal(0)) == Decimal(inps)


def test_the_parental_leave_by_the_hour() -> None:
    """Half the day of the month before (p. 15): ten mornings of March, five days.

    40 hours of 1,444.26 / 173 come off, 333.93; INPS pays 5 x 52.1538 x 30%.
    """
    mornings = tuple(
        LeaveHours(date(2026, 3, d), Decimal(4))
        for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13)
    )
    leave = HourlyParentalLeaveEvent(
        mornings,
        date(2025, 6, 1),
        ParentalLeaveTaken(90, 90, 0),
        Decimal(8),
        parental_base_pay=_BASE,
        local_hourly_agreement=False,
    )
    result = _run(leave)

    assert _items(result) == _money({"abs": "333.93", "inps": "78.23"})
    assert _accrued(result) == _accrued(_run())


@pytest.mark.parametrize(
    ("month", "paid"),
    [
        (3, {"abs": "277.75", "inps": "260.77"}),
        (11, {"abs": "282.55", "inps": "265.28", "intg": "3.45"}),
    ],
    ids=["march", "4-november"],
)
def test_five_days_of_the_father(month: int, paid: dict[str, str]) -> None:
    """INPS alone; on 4 November the rest of the daily pay."""
    days = tuple(date(2026, month, day) for day in range(2, 7))
    leave = PaternityLeaveEvent(days, paternity_base_pay=_BASE)

    assert _items(_run(leave, month=month)) == _money(paid)


@pytest.mark.parametrize(
    ("level", "paid"),
    [("5", {"abs": "395.57", "inps": "395.57"}), ("2", {})],
    ids=["operaio", "impiegato"],
)
def test_the_marriage_leave(level: str, paid: dict[str, str]) -> None:
    """The month is paid whole; INPS refunds 7 / 26 of 1,469.26 of an operaio."""
    days = tuple(date(2026, 9, day) for day in range(7, 24))
    wedding = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    result = _run(wedding, month=9, level=level)

    assert _items(result) == _money(paid)
    assert result.period_gross - _items(result).get("inps", Decimal(0)) == (
        _run(month=9, level=level).period_gross
    )


def test_twenty_days_of_the_law_after_violence() -> None:
    """20 x 52.1538 of INPS, and every accrual whole.

    The deduction is 20 / 26 of each element: 1,003.82 + 39.32 + 67.82.
    """
    result = _run(_violence(before=0))

    assert _items(result) == _money({"abs": "1110.96", "inps": "1043.08"})
    assert _accrued(result) == _accrued(_run())


def test_twenty_days_more_at_seventy_per_cent() -> None:
    """70% of 1,110.96, and no ferie, twelfth or TFR for those days.

    The firm alone pays the twenty days, so the month has 26 days of pay and the
    INPS base is their minimum, 26 x 58.13 = 1,511.38.  The TFR is (1,444.26 -
    1,110.96) / 13.5 less 0.50% of 1,511: 24.69 - 7.56.
    """
    result = _run(_violence(before=90))

    assert _items(result) == _money({"abs": "1110.96", "own": "777.67"})
    assert _accrued(result) == ([Decimal(2)], [Decimal(0)] * 3)
    assert tfr_quota(result) == Decimal("17.13")


def test_the_leave_after_violence_by_the_hour() -> None:
    """Half the day (2025, p. 3): ten days of four hours, 10 x 52.1538 / 2."""
    days = (date(2026, 3, d) for d in (2, 3, 4, 5, 6, 9, 10, 11, 12, 13))
    leave = GenderViolenceLeaveEvent(
        hours=tuple(LeaveHours(day, Decimal(4)) for day in days),
        violence_base_pay=_BASE,
    )
    result = _run(leave)

    assert _items(result) == _money({"habs": "333.93", "inps": "260.77"})
    assert _accrued(result) == _accrued(_run())


def _violence(before: int) -> GenderViolenceLeaveEvent:
    weeks = (date(2026, 3, day) for day in range(2, 29))
    return GenderViolenceLeaveEvent(
        days=tuple(day for day in weeks if day.weekday() < 5),
        days_taken_before=Decimal(before),
        violence_base_pay=_BASE,
    )
