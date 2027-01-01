"""Metalmeccanico artigianato, new article Festività (renewal 19 November 2024).

Operai: "Le festività che coincidono con la domenica saranno retribuite
nella misura di 1/6 dell'orario contrattuale", and 4 November celebrated on
a Sunday likewise (p. 13): a sixth of the 40-hour week, 40 / 6 hours, at the
hourly pay, the monthly pay over 173.  Impiegati: "una quota giornaliera
della retribuzione globale di fatto, pari a 1/26" (p. 14).

On Sunday 1 November 2026 fall both Ognissanti and 4 November, celebrated on
the first Sunday of November: two quotas.  An undeclared category on a
level that admits both reads no clause: the CCNL holidays stay open.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.sunday_holiday.services import CAPABILITY
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CENT = Decimal("0.01")
_CCNL = "metalmeccanico-artigianato"


def _november(level: str, category: WorkerCategory | None) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(2026, 11),
            payment_date=date(2026, 11, 27),
            ccnl_id=_CCNL,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=EmploymentSector.PRIVATE,
            weekly_rest_day=Weekday.SUNDAY,
            category=category,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _quota(result: PeriodResult) -> tuple[Decimal, str, Decimal]:
    (decision,) = [d for d in result.decisions if d.capability == CAPABILITY]
    assert decision.amount is not None
    return decision.amount, str(decision.inputs["days"]), result.period_gross


def test_an_operaio_is_paid_a_sixth_of_the_week_each() -> None:
    """2 x monthly / (173 / (40 / 6))."""
    amount, days, gross = _quota(_november("4", WorkerCategory.OPERAIO))
    monthly = gross - amount
    per_day = monthly / (Decimal(173) / (Decimal(40) / 6))

    assert days == "2026-11-01,2026-11-01"
    assert amount == (per_day * 2).quantize(_CENT, rounding=ROUND_HALF_UP)


def test_an_impiegato_is_paid_a_twenty_sixth_each() -> None:
    """2 x monthly / 26 on the impiegato level."""
    amount, _days, gross = _quota(_november("1", None))
    monthly = gross - amount

    assert amount == (monthly / 26 * 2).quantize(_CENT, rounding=ROUND_HALF_UP)


def test_an_unknown_category_reads_no_clause() -> None:
    """Level 4 admits both categories; the notice explains the unread quota."""
    result = _november("4", None)
    (notice,) = (
        i for i in result.issues if i.code == "sunday_holiday_quota_unresolved"
    )
    assert not notice.blocks
