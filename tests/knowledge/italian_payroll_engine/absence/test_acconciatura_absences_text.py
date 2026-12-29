"""Acconciatura: the work injury and the leave after a violence.

- Art. 31 of the renewal of 8 September 2014 (PDF p. 8): "fino alla guarigione
  clinica [...] un trattamento integrativo a carico dell'azienda, calcolato sulla
  retribuzione normale di fatto al netto delle ritenute a carico del lavoratore, tale
  da fargli conseguire complessivamente un importo pari al 100% della retribuzione".
- Art. 61 bis of the renewal of 20 May 2024 (PDF p. 16): "ulteriori 3 mesi di
  aspettativa di cui 2 retribuiti con una indennità erogata dall'azienda, pari al 30 %
  della retribuzione tabellare", without "effetti sugli istituti indiretti e
  differiti"; the third month is "di 30 giorni" and is not paid.

By hand, level 3 with three increments, 1,495.25 a month, 8.643064 an hour:

- injury of 2 March 2026: 21 days of 8 hours, 1,452.04, three of waiting whole,
  207.44.  INAIL pays 26 days at 60% of 1,495.25 / 173 x 40 / 6 x 13 / 12 = 62.4221,
  973.79, free of the 9.19% of INPS; the 18 days are 1,244.60 gross.
  With FSBA 0.25% (20 employees), 1 - 0.0919 - 0.0025 = 0.9056;
  the employer adds 1,244.60 - 973.79 / 0.9056 = 169.30;
- the 90 days of the law ending in July, August and September are 30% of 1,472.00;
  1 and 2 October 16 hours of 1,492.00.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_NINETY = Decimal(90)


def _run(*events: WorkEvent, month: int, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events,
        month=month,
        ccnl_id=_ID,
        level_code="3",
        category=WorkerCategory.OPERAIO,
        **worker,
    )


def _event(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _working_days(first: date, last: date) -> tuple[date, ...]:
    span = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return tuple(day for day in span if day.weekday() <= 4)


def test_the_injury_reaches_the_whole_net_pay() -> None:
    """The waiting days whole; 1,244.60 - 973.79 / 0.9056 = 169.30."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))

    assert _event(_run(injury, month=3)) == {
        "abs": Decimal("1452.04"),
        "crnz": Decimal("207.44"),
        "intg": Decimal("169.30"),
    }


@pytest.mark.parametrize(
    ("month", "taken", "paid", "gross"),
    [
        (8, "1495.25", "441.60", "441.60"),
        (9, "1495.25", "441.60", "441.60"),
        (10, "140.14", "41.40", "1416.51"),
    ],
    ids=["august", "september", "to-2-october"],
)
def test_two_months_at_thirty_per_cent(
    month: int, taken: str, paid: str, gross: str
) -> None:
    """A whole month is the month whatever its working days, 21 or 22."""
    leave = GenderViolenceLeaveEvent(
        days=_working_days(date(2026, 8, 3), date(2026, 10, 2)),
        days_taken_before=_NINETY,
    )
    result = _run(leave, month=month)

    assert _event(result) == {"abs": Decimal(taken), "own": Decimal(paid)}
    posted = amounts(result, "base_salary") + amounts(result, "seniority")
    assert sum(posted) - Decimal(taken) + Decimal(paid) == Decimal(gross)
    assert "violence_base_pay" not in {b.detail for b in result.blockers}


def test_the_two_months_have_no_effect_on_the_rest() -> None:
    """No TFR nor leave in August; the thirteenth stays at the seven months to July."""
    leave = GenderViolenceLeaveEvent(
        days=_working_days(date(2026, 8, 3), date(2026, 8, 31)),
        days_taken_before=_NINETY,
    )
    result = _run(leave, month=8)

    assert amounts(result, "tfr") == [Decimal(0)]
    assert {b.accrued for b in result.leave_balances} == {Decimal(0)}
    assert [m.months for m in result.extra_months] == [Decimal(7)]


def test_the_month_of_the_ninetieth_day() -> None:
    """INPS to 13 March, then 14 March on: 12 days of 8 hours at 30%.

    1,472.00 x 96 / 173 x 30% = 245.05.
    """
    leave = GenderViolenceLeaveEvent(
        days=_working_days(date(2026, 3, 2), date(2026, 3, 31)),
        days_taken_before=Decimal(80),
        violence_base_pay=InpsSicknessBase(Decimal("1495.25"), Decimal(0)),
    )
    paid = _event(_run(leave, month=3))

    assert paid["own"] == Decimal("245.05")
    assert paid["inps"] == Decimal("539.95")


def test_a_day_by_the_hour_at_thirty_per_cent() -> None:
    """1,472.00 / 173 x 4 x 30% = 10.21, the increments left out."""
    leave = GenderViolenceLeaveEvent(
        hours=(LeaveHours(date(2026, 8, 3), Decimal(4)),), days_taken_before=_NINETY
    )

    assert _event(_run(leave, month=8))["own"] == Decimal("10.21")


@pytest.mark.parametrize(
    ("before", "last", "field"),
    [
        (90, date(2026, 10, 5), "GenderViolenceLeaveEvent.days"),
        (91, date(2026, 8, 31), "GenderViolenceLeaveEvent.days_taken_before"),
    ],
    ids=["the-third-month", "a-start-not-stated"],
)
def test_the_leave_no_one_pays(before: int, last: date, field: str) -> None:
    """The two months from 3 August end on 2 October."""
    leave = GenderViolenceLeaveEvent(
        days=_working_days(date(2026, 8, 3), last), days_taken_before=Decimal(before)
    )
    with pytest.raises(InvalidInputError) as raised:
        _run(leave, month=8)
    assert raised.value.field == field
