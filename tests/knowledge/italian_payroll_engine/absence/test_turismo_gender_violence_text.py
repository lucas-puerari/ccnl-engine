"""The leave of the women victims of gender violence, Turismo Federalberghi.

Art. 177 bis, inserted after art. 177 of the 2010 text by the renewal of 5
July 2024 (PDF a84052fc9e30, p. 50, scan read by OCR on the page image):

- c. 5: "Durante il periodo di congedo, la lavoratrice ha diritto a percepire
  un'indennità corrispondente all'ultima retribuzione, con riferimento alle
  voci fisse e continuative del trattamento [...] L'indennità viene anticipata
  dal datore di lavoro e posta a conguaglio con i contributi dovuti
  all'INPS";
- c. 6: the leave counts "ai fini della maturazione delle ferie, della
  tredicesima mensilità, della quattordicesima mensilità e del trattamento di
  fine rapporto";
- c. 7: on request the leave "sarà prorogato di ulteriori tre mesi, con
  diritto al pagamento di una indennità corrispondente all'ultima
  retribuzione, con riferimento alle voci fisse e continuative del
  trattamento": 90 more working days, the employer's.

A level 4 impiegata hired in 2025, March 2026: EUR 1,660.69 a month, as in
February, 14 payments.  The INPS daily base of February (art. 23 D.Lgs.
151/2001 by INPS circ. 65/2016 par. 1): 1660.69 x 14 / 12 / 30 = 64.582389.
A whole day is deducted at 1/26 (art. 150 of the 2010 text): 63.872692, two
days 127.75, five days 319.36.  An hourly day of 4 hours, half of an 8-hour
day (c. 4), at 1660.69 / 172 (art. 151) = 9.655174 an hour: 38.62, and INPS
pays it half the daily indemnity.

- Five whole days (2-6 March) and one hourly day (9 March): indemnity
  5.5 x 64.582389 = 355.20; deductions 319.36 and 38.62.
- After 89.5 days: half of 2 March is INPS's (0.5 x 64.582389 = 32.29), the
  other half and 3 March the employer's (1.5 x 63.872692 = 95.81); deduction
  127.75.
- After 90 days: the five days are deducted (319.36) and paid back whole by
  the employer (319.36), so the month is paid as worked.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("turismo-federalberghi")

_HIRED = date(2025, 1, 1)
_FEBRUARY = InpsSicknessBase(Decimal("1660.69"), Decimal(0))
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_HOURLY = (LeaveHours(date(2026, 3, 9), Decimal(4)),)


def _run(*events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _leave(
    days: tuple[date, ...] = (),
    hours: tuple[LeaveHours, ...] = (),
    before: Decimal = Decimal(0),
) -> GenderViolenceLeaveEvent:
    return GenderViolenceLeaveEvent(
        days=days,
        hours=hours,
        days_taken_before=before,
        violence_base_pay=_FEBRUARY,
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return sorted(i.amount for i in result.pay_items if i.kind == kind)


def _flat(value: object, prefix: str = "") -> dict[str, object]:
    if is_dataclass(value) and not isinstance(value, type):
        out: dict[str, object] = {}
        for item in fields(value):
            out.update(_flat(getattr(value, item.name), f"{prefix}{item.name}."))
        return out
    return {prefix.rstrip("."): value}


def _changed(plain: PeriodResult, leave: PeriodResult) -> set[str]:
    before, after = _flat(plain.closing_state), _flat(leave.closing_state)
    return {key for key in before if before[key] != after.get(key)}


def test_the_statutory_days_are_paid_by_inps_through_the_employer() -> None:
    """Cc. 2-5: 5.5 days of indemnity at the last pay; the days are deducted."""
    result = _run(_leave(_WEEK, _HOURLY))

    assert _items(result, "maternity_item") == [Decimal("355.20")]
    assert _items(result, "absence_deduction") == [
        Decimal("38.62"),
        Decimal("319.36"),
    ]
    assert _items(result, "absence_integration_item") == []


def test_the_leave_keeps_ferie_ratei_and_tfr() -> None:
    """C. 6: ferie, the 13th, the 14th and the TFR accrue; the INPS base loses the days.

    The TFR quota differs only by the 0.50% of the lower INPS base it is net
    of (L. 297/1982 art. 3 c. 15).
    """
    assert _changed(_run(), _run(_leave(_WEEK, _HOURLY))) == {
        "accrual.inps_bases",
        "accrual.tfr_quotas",
        "cash.earnings.gross",
        "cash.earnings.inps_employee",
        "cash.earnings.taxable",
        "cash.tax.irpef",
    }


def test_the_days_across_the_ninetieth_split_between_inps_and_the_employer() -> None:
    """C. 7: past the 90 statutory days the employer pays the last pay."""
    days = (date(2026, 3, 2), date(2026, 3, 3))
    result = _run(_leave(days, before=Decimal("89.5")))

    assert _items(result, "maternity_item") == [Decimal("32.29")]
    assert _items(result, "absence_integration_item") == [Decimal("95.81")]
    assert _items(result, "absence_deduction") == [Decimal("127.75")]


def test_the_three_months_added_are_paid_as_worked() -> None:
    """C. 7 at full pay: the net, the INPS base and the TFR match the plain month."""
    plain = _run()
    leave = _run(_leave(_WEEK, before=Decimal(90)))

    assert _items(leave, "absence_deduction") == [Decimal("319.36")]
    assert _items(leave, "absence_integration_item") == [Decimal("319.36")]
    assert _items(leave, "maternity_item") == []
    assert leave.period_net == plain.period_net
    assert _changed(plain, leave) == {"cash.earnings.gross"}


def test_a_day_past_the_six_months_is_refused() -> None:
    """90 statutory days and 90 of c. 7 taken: no one pays another day."""
    with pytest.raises(InvalidInputError, match="the 90 the CCNL adds"):
        _run(_leave(_WEEK[:1], before=Decimal(180)))
