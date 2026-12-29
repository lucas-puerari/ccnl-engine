"""Logistica art. 63 B cc. 8-10, the parts of the INAIL indemnity (p. 89).

Read on the page image of the testo unico of 25 September 2025:

- c. 8: the part "afferente i ratei di 13a e 14a mensilità, anche quella
  afferente le ferie e i riposi compensativi, sarà trattenuta dall'azienda";
- c. 9: where the indemnity is "maggiore del trattamento previsto dal presente
  articolo e anticipato dall'Azienda, l'intera indennità risulterà acquisita dal
  lavoratore e da parte dell'azienda non si farà luogo a ritenute";
- c. 10: the company may "recuperare l'anticipazione corrisposta".

Injured on Friday 9 January 2026, hired on 1 January 2025: full pay for three
months, to 9 April, then half.  INAIL pays 60% to that day and 75% after it, more than
the half.  The employer states 12.88 a day for the 13th and 14th, 6.00 for the ferie.

- March, in full: nothing of those parts.
- April: 21 days from the 10th, 12.88 x 0.75 x 21 = 202.86 and 94.50.
- May: 31 days, 12.88 x 0.75 x 31 = 299.46 and 139.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"


def _run(
    ccnl_id: str,
    level: str,
    month: int,
    hired: date = date(2025, 1, 1),
    *,
    stated: bool = True,
) -> PeriodResult:
    """Run a month of an injury of 9 January 2026.

    Returns:
        The result of the month.
    """
    parts = (Decimal("12.88"), Decimal("6.00")) if stated else (None, None)
    return commercio_run(
        WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31), *parts),
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(hired, None),
    )


def _parts(result: PeriodResult) -> tuple[Decimal | None, Decimal | None]:
    """Return the ratei and the ferie paid with the INAIL indemnity.

    Returns:
        Each amount, ``None`` without its item.
    """
    paid = {i.item_id.rsplit("evt0_", 1)[-1]: i.amount for i in result.pay_items}
    return paid.get("inail_ratei"), paid.get("inail_ferie")


def _check(ccnl_id: str, level: str) -> None:
    """Check the months of full pay, of the change and of half pay."""
    assert _parts(_run(ccnl_id, level, 3)) == (None, None)
    april, may = _run(ccnl_id, level, 4), _run(ccnl_id, level, 5)
    assert _parts(april) == (Decimal("202.86"), Decimal("94.50"))
    assert _parts(may) == (Decimal("299.46"), Decimal("139.50"))
    windows = may.closing_state.accrual.extra_month_windows
    assert not any(w.insurer_ratei for w in windows)
    assert not may.closing_state.accrual.leave.insurer_ferie


@pytest.mark.census("logistica-trasporto-confetra")
def test_staff_keep_the_whole_indemnity() -> None:
    """Level 3: the parts on the half-pay days alone, nothing withheld later."""
    _check(_STAFF, "3")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_drivers_keep_the_whole_indemnity() -> None:
    """Level C3: the same clause, the indemnity advanced on the payslip."""
    _check(_TRAVEL, "C3")
    advanced = {i.item_id.rsplit("_", 1)[1] for i in _run(_TRAVEL, "C3", 3).pay_items}
    assert "inail" in advanced


@pytest.mark.parametrize(("ccnl_id", "level"), [(_STAFF, "3"), (_TRAVEL, "C3")])
def test_over_five_years_the_full_pay_lasts_five_months(
    ccnl_id: str, level: str
) -> None:
    """To 9 June: then 21 days, 12.88 x 0.75 x 21 = 202.86 and 94.50."""
    hired = date(2020, 1, 1)
    assert _parts(_run(ccnl_id, level, 5, hired)) == (None, None)
    june = _parts(_run(ccnl_id, level, 6, hired))
    assert june == (Decimal("202.86"), Decimal("94.50"))


def test_the_ferie_not_stated_are_a_notice_on_the_half_pay_days() -> None:
    """None in March, the ferie in May: the ratei are derived.

    1,946.84 / 168 x 39 / 6 x 2 / 12 = 12.55 a day, x 0.75 x 31 = 291.88.
    """
    facts = {"inail_extra_months_pay", "inail_ferie_pay"}
    march, may = (_run(_STAFF, "3", m, stated=False) for m in (3, 5))
    assert not facts & {i.fact for i in march.issues}
    assert facts & {i.fact for i in may.issues} == {"inail_ferie_pay"}
    assert _parts(march) == (None, None)
    assert _parts(may) == (Decimal("291.88"), None)
