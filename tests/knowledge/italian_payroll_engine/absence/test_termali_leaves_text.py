"""Terme Federterme: the permits, the leaves and the injury of a monthly worker.

CCNL of 8 October 2024 (PDF 5032131e3e37).  A permit the CCNL pays leaves the
month whole: the test states what the same hours take off without a right to
pay, 1,464.11 / 173.33 = 8.446951 an hour at level 5 in March 2026.

- art. 33 I (p. 44): "un permesso di giorni 15 consecutivi di calendario, con
  decorrenza della retribuzione, per contrarre matrimonio", 9 to 23 March, 11
  working days;
- art. 10-bis II (p. 20): "tre giorni complessivi lavorativi, di permesso
  retribuito all'anno" for a bereavement or a grave illness;
- art. 75 I (p. 66): assemblies "fino a 10 ore all'anno" at the normal pay, and
  art. 1 E) XIV (p. 14) one hour more a year on violence and harassment;
- art. 71 III (p. 65): 75 hours a year for the members of the union bodies;
- art. 71 VI, VII and note (p. 65): an hour for each employee and 10% more for
  the R.S.U., 22 hours in a firm of 20;
- art. 47 III (p. 56): the day of the exam and the two working days before a
  university one;
- art. 4 II b) (p. 17): "permessi retribuiti per le ore effettive di corso";
- art. 10-bis IV, VII and VIII (p. 20): 30 days a year for the care of the
  disabled workers, at the pay of the sickness, read as 100% from the first
  day, and out of the comporto;
- art. 11 II (p. 20): short permits without pay "di durata non superiore a 3
  giorni - senza interruzione dell'anzianità".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from tests.knowledge.italian_payroll_engine.compensation.test_termali_monthly_pay_text import (  # noqa: E501
    monthly_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("aziende-termali-federterme")

_MARCH = PayrollRun.regular(2026, 3)
_HIRED = date(2025, 1, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))


def _march(level: str, *events: WorkEvent) -> PeriodResult:
    return monthly_run(level, _MARCH, _HIRED, *events)


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize(
    ("first", "last", "hours", "value"),
    [
        (9, 23, 88, "743.33"),
        (9, 11, 24, "202.73"),
        (9, 10, 10, "84.47"),
        (9, 9, 1, "8.45"),
        (2, 13, 75, "633.52"),
        (9, 11, 22, "185.83"),
        (10, 12, 24, "202.73"),
        (9, 9, 6, "50.68"),
        (9, 20, 80, "675.76"),
    ],
    ids=[
        "marriage",
        "bereavement",
        "assembly",
        "harassment-assembly",
        "union-directors",
        "union-representatives",
        "university-exam",
        "ecm-course",
        "care-of-the-disabled",
    ],
)
def test_a_paid_permit_keeps_the_month_whole(
    first: int, last: int, hours: int, value: str
) -> None:
    """The month is paid whole; the same hours without a right take ``value``."""
    unpaid = AbsenceEvent(
        date(2026, 3, first),
        Decimal(hours),
        end_date=date(2026, 3, last),
        suspends_accrual=False,
        no_pay_due=False,
    )

    assert _march("5").period_gross == Decimal("1464.11")
    assert _items(_march("5"), "absence_deduction") == []
    assert _items(_march("5", unpaid), "absence_deduction") == [Decimal(value)]


def test_a_short_permit_without_pay_keeps_the_ratei() -> None:
    """Three days take 202.73 off, and none of the twelfths of the 13th."""
    permit = AbsenceEvent(
        _WEEK[0],
        Decimal(24),
        end_date=_WEEK[2],
        suspends_accrual=False,
        no_pay_due=True,
    )
    result = _march("5", permit)

    assert _items(result, "absence_deduction") == [Decimal("202.73")]
    assert result.extra_months == _march("5").extra_months


def test_a_disciplinary_suspension_takes_its_days_off() -> None:
    """Art. 62 II c (p. 61), three days: 1,464.11 / 173.33 x 24 = 202.73."""
    suspension = AbsenceEvent(
        _WEEK[0],
        Decimal(24),
        end_date=_WEEK[2],
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )

    assert _items(_march("5", suspension), "absence_deduction") == [Decimal("202.73")]


def _violence(before: int, days: tuple[date, ...] = _WEEK) -> GenderViolenceLeaveEvent:
    return GenderViolenceLeaveEvent(
        days=days,
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("1681.94"), Decimal(0)),
    )


def test_the_leave_of_the_victims_of_violence_is_paid_for_six_months() -> None:
    """Art. 1 F) V and VII (p. 15): three months of INPS, three of the firm.

    Level 3, 1,681.94: five days are 1,681.94 / 173.33 x 40 = 388.15.
    """
    first, second = _march("3", _violence(85)), _march("3", _violence(175))

    assert _items(first, "absence_integration_item") == []
    assert len(_items(first, "maternity_item")) == 1
    assert _items(second, "absence_deduction") == [Decimal("388.15")]
    assert _items(second, "absence_integration_item") == [Decimal("388.15")]
    assert second.period_net == _march("3").period_net
    with pytest.raises(InvalidInputError, match="the 90 the CCNL adds"):
        _march("3", _violence(180, _WEEK[:1]))


def test_the_day_of_the_injury_is_paid_whole() -> None:
    """Art. 46 III (p. 55): "all'intera retribuzione per la giornata"."""
    day = date(2026, 3, 11)
    result = _march("3", WorkInjuryEvent(day, day))

    assert _items(result, "absence_deduction") == []
    assert result.period_net == _march("3").period_net


def test_the_parental_leave_by_the_hour() -> None:
    """Art. 10 V (p. 19): four half days in March 2026, a child of June 2025.

    1,681.94 / 173.33 x 16 = 155.26 off.  INPS pays 80% of the day of the pay
    before, 1,681.94 / 30 + 2 x 1,681.94 / 360 = 65.41, for two days: 104.65.
    """
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(4)) for day in (2, 3, 4, 5)),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2025, 9, 1),
    )
    result = _march("3", leave)

    assert _items(result, "absence_deduction") == [Decimal("155.26")]
    assert _items(result, "maternity_item") == [Decimal("104.65")]
