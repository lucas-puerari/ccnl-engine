"""ANASTE: the parents, the other leaves, the study hours and the recall.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages.  Level 4, no increment, March 2026: 1,562.10 a month, 60.0808 a day over
26, 9.525 an hour over 164; with the 13th 1,692.275 a month, 56.4092 a day over
30, the base of INPS.

- Art. 46 c. 15 (p. 51): the maternity "sino al raggiungimento del 100% della
  retribuzione [...] entro il limite massimo di 5 (cinque) mesi".  31 days at 80%
  are 1,398.95, a thirteenth of them for the 13th (declared): the top-up is
  1,562.10 less 1,291.34 = 270.76.
- C. 23: the 13th of the leave "limitatamente all'aliquota corrispondente al
  20%", tested with the state of the year in ``extra_month/test_maternity_share``.
- Cc. 7, 9, 16-19 (pp. 50-51) and art. 47 (p. 52): the leaves of the law as INPS
  pays them; five days for a sick child "non retribuiti".
- Art. 54 bis (p. 55): 120 days "pari al 100% delle voci fisse e continuative":
  90 from INPS, 30 from the employer (declared).
- Art. 45 (p. 49): the recall keeps the job; the indemnity of L. 653/1940.
- Arts. 12 (p. 14), 51 cc. 2-3, 54 (pp. 53-54) and 81 (p. 69): days with
  no pay, "senza decorrenza dell'anzianità ad alcun effetto".
- Art. 57 (p. 57): 190 paid hours a year; c. 9 withholds those of who resigns
  within two years of the qualification: 20 hours, 190.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from tests.knowledge.italian_payroll_engine.anaste_cases import PART_TIME, anaste_run
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

_FIRST, _LAST = date(2026, 3, 1), date(2026, 3, 31)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_PAY = Decimal("1562.10")
_BASE = InpsSicknessBase(_PAY, Decimal(0))


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _accruals(result: PeriodResult) -> tuple[object, ...]:
    # The months of the 13th, and the ferie and ROL of the month.
    leave = [b.accrued for b in result.leave_balances if b.year == _FIRST.year]
    return ([m.months for m in result.extra_months], leave)


def _off(hours: str, days: int | None, *, whole_month: bool = False) -> AbsenceEvent:
    return AbsenceEvent(
        _FIRST if whole_month else _WEEK[0],
        Decimal(hours),
        end_date=_LAST if whole_month else _WEEK[0],
        working_days=days,
        no_pay_due=True,
        suspends_accrual=whole_month,
    )


@pytest.mark.parametrize(
    ("first", "topped"),
    [
        (date(2026, 3, 1), [Decimal("270.76")]),
        (date(2025, 11, 1), [Decimal("270.76")]),
        (date(2025, 10, 1), []),
    ],
    ids=["first-month", "fifth-month", "sixth-month"],
)
def test_the_maternity_reaches_the_whole_pay_for_five_months(
    first: date, topped: list[Decimal]
) -> None:
    """The part of INPS for the 13th stays beside the pay; the ferie accrue."""
    result = anaste_run(MaternityLeaveEvent(_FIRST, _LAST, first_day_of_leave=first))

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal("1398.95")]
    assert amounts(result, "2026-03-regular_evt0_intg") == topped
    assert _accruals(result)[1] == _accruals(anaste_run())[1]


def test_the_two_april_holidays_exclude_the_thirteenth_from_inps_offset() -> None:
    """Art. 46 cc. 15, 23: 60.08 - 41.656 - 10.414 = 8.01 per holiday.

    Easter Monday and 25 April add 16.02 to the ordinary 312.42.
    """
    result = anaste_run(
        MaternityLeaveEvent(date(2026, 4, 1), date(2026, 4, 30)), month=4
    )
    assert amounts(result, "2026-04-regular_evt0_inps") == [Decimal("1353.82")]
    assert amounts(result, "2026-04-regular_evt0_intg") == [Decimal("328.44")]


@pytest.mark.parametrize(
    ("before", "inps"), [(90, "507.68"), (0, "1353.82")], ids=["30", "80"]
)
def test_the_parental_leave(before: int, inps: str) -> None:
    """April, 30 days at 56.4092: INPS alone, 30% or 80%."""
    event = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(before, 0, 0),
    )
    result = anaste_run(event, month=4)

    assert _items(result, "maternity_item") == [Decimal(inps)]
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("event", "lost", "paid"),
    [
        (PaternityLeaveEvent(_WEEK), "300.40", "282.05"),
        (
            NursingRestEvent(
                tuple(LeaveHours(day, Decimal(2)) for day in _WEEK), date(2025, 12, 1)
            ),
            "95.25",
            "95.25",
        ),
        (DisabilityPermitEvent(days=_WEEK[:3]), "180.24", "180.24"),
        (
            GenderViolenceLeaveEvent(days=_WEEK, violence_base_pay=_BASE),
            "300.40",
            "282.05",
        ),
    ],
    ids=["father", "nursing", "disabled-relative", "violence"],
)
def test_the_leaves_inps_pays(event: WorkEvent, lost: str, paid: str) -> None:
    """The days or the hours off the pay, and the indemnity in their place."""
    result = anaste_run(event)

    assert _items(result, "absence_deduction") == [Decimal(lost)]
    assert _items(result, "maternity_item") == [Decimal(paid)]


def _violence(before: int) -> PeriodResult:
    return anaste_run(
        GenderViolenceLeaveEvent(
            days=_WEEK, violence_base_pay=_BASE, days_taken_before=Decimal(before)
        )
    )


@pytest.mark.parametrize("before", [90, 115], ids=["91st-day", "120th-day"])
def test_the_thirty_days_after_those_of_inps(before: int) -> None:
    """Five days off the pay, 300.40, and the same from the employer."""
    result = _violence(before)

    assert result.period_gross - _PAY == Decimal("300.40")
    assert _items(result, "absence_deduction") == [Decimal("300.40")]
    assert _items(result, "maternity_item") == []


def test_no_one_pays_the_leave_past_120_days() -> None:
    """The run stops at the 121st."""
    with pytest.raises(InvalidInputError, match="no one pays it"):
        _violence(116)


@pytest.mark.parametrize(
    ("hours", "days", "lost"),
    [("7.6", 1, "60.08"), ("20", None, "190.50")],
    ids=["day", "twenty-hours"],
)
def test_the_days_and_hours_without_pay(
    hours: str, days: int | None, lost: str
) -> None:
    """A sick child, a union officer, the study withheld: the ratei stay."""
    result = anaste_run(_off(hours, days))

    assert _items(result, "absence_deduction") == [Decimal(lost)]
    assert _accruals(result) == _accruals(anaste_run())


def test_a_month_of_leave_accrues_nothing() -> None:
    """No pay, no ferie, no ROL, no twelfth of the 13th, no TFR."""
    result = anaste_run(_off("167.2", 22, whole_month=True))

    assert _items(result, "absence_deduction") == [_PAY]
    assert tfr_quota(result) == Decimal(0)
    assert _accruals(result) == ([Decimal(2)], [Decimal(0), Decimal(0)])


def test_a_month_of_recall() -> None:
    """The indemnity with its rateo; the TFR stays on the pay: 1,562.10 / 13.5."""
    result = anaste_run(MilitaryRecallEvent(_FIRST, _LAST))

    assert _items(result, "absence_deduction") == [_PAY]
    assert _items(result, "maternity_item") == [Decimal("1692.27")]
    assert tfr_quota(result) == Decimal("115.71")


@pytest.mark.parametrize("worker", [{}, PART_TIME], ids=["full", "part"])
def test_the_paid_hours_of_study(worker: dict[str, object]) -> None:
    """The 190th hour is in the pay, the one after it is refused."""

    def gross(taken_before: int) -> Decimal:
        study = StudyPermitEvent(
            _WEEK[0],
            StudyPermitKind.RIGHT_TO_STUDY,
            Decimal(1),
            Decimal(taken_before),
        )
        return anaste_run(study, **worker).period_gross  # type: ignore[arg-type]

    assert gross(189) == anaste_run(**worker).period_gross  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="the CCNL pays"):
        gross(190)
