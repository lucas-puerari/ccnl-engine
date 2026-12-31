"""Logistica: the hires of a plan and the old staff of the general warehouses.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 4 bis c. 3 (p. 16), the hires of a plan agreed with the unions: 12
  hours of ROL and 1 day of ex festività in the first year, 24 and 2.5 in the
  second, 36 and 3.5 in the third, all (40 and 4 days of 8 hours) from the
  fourth; a driver 1.5, 2.5 and 4 of the 4.5 days of permit.  The increments
  of art. 17 mature "a decorrere dal 4° anno di assunzione".  A firm with
  public incentives gives both from the third year;
- art. 24, norma transitoria (pp. 45-46): the impiegati of the general
  warehouses in service on 1 April 1975 keep 25 days of ferie, not 22;
- art. 17, norme transitorie (p. 41): the increments the same firms had
  matured at 30 December 1983 "saranno definitivamente congelati".

An increment is 24.27 at level 3 and 24.79 at C3, one each two years, five at
most: a hire of 1 January 2019 has three in June 2026 (7 years and a half) and
two when the first three years, or two, do not count.
"""

from __future__ import annotations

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.seniority.earned.models import EarnedIncrements
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_STAFF = ("logistica-trasporto-confetra", "3")
_DRIVER = ("logistica-trasporto-confetra-viaggiante", "C3")
_PLAN = "piano_assunzioni"
_FUNDED = "piano_assunzioni_incentivato"
_KEPT = EarnedIncrements(15, Decimal("41.32"))


def _run(
    worker: tuple[str, str],
    hired: date,
    role: str | None = None,
    *,
    month: int = 1,
    legacy: bool = False,
    earned: EarnedIncrements | None = None,
    category: WorkerCategory | None = None,
    week_days: int | None = None,
) -> PeriodResult:
    ccnl_id, level = worker
    since = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    if earned is not None:
        since = SeniorityFact(
            as_of=date(2026, 1, 1),
            months=600,
            source=SenioritySource.EMPLOYER_RECORDS,
            earned=earned,
        )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                full_time_week_days=week_days,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=since,
                roles=frozenset({role} if role else ()),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            facts=PeriodFacts(),
            opening_state=fresh_tax_year(2026),
        )
    )


def _yearly(result: PeriodResult) -> dict[str, Decimal]:
    """Return the leave of a year at the pace of January 2026.

    Returns:
        The twelfths of the month by bucket, days or hours of a year.
    """
    return {
        b.bucket.value: round(b.accrued_twelfths, 6)
        for b in result.closing_state.accrual.leave.balances
    }


def _increments(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("seniority")),
        Decimal(0),
    )


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_permits_of_a_plan_hire() -> None:
    """12, 24, 36, 40 hours of ROL and 8, 20, 28, 32 of ex festività."""
    owed = [
        _yearly(_run(_STAFF, date(year, 1, 1), _PLAN))
        for year in (2026, 2025, 2024, 2023)
    ]
    assert [o["rol"] for o in owed] == [12, 24, 36, 40]
    assert [o["ex_festivita"] for o in owed] == [8, 20, 28, 32]
    funded = _yearly(_run(_STAFF, date(2024, 1, 1), _FUNDED))
    assert funded["rol"] == 40
    assert funded["ex_festivita"] == 32
    other = _yearly(_run(_STAFF, date(2026, 1, 1)))
    assert other["rol"] == 40
    assert other["ex_festivita"] == 32


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_permits_of_a_driver_of_a_plan() -> None:
    """1.5, 2.5, 4 and 4.5 days, 4.5 at once outside a plan."""
    owed = [
        _yearly(_run(_DRIVER, date(year, 1, 1), _PLAN))
        for year in (2026, 2025, 2024, 2023)
    ]
    days = ("1.5", "2.5", "4", "4.5")
    assert [o["giornate_permesso"] for o in owed] == [Decimal(d) for d in days]
    assert [o["ex_festivita"] for o in owed] == [8, 20, 28, 32]
    other = _yearly(_run(_DRIVER, date(2026, 1, 1)))
    assert other["giornate_permesso"] == Decimal("4.5")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_increments_of_a_plan_hire() -> None:
    """Three increments are 72.81, two 48.54; none in the fourth year."""
    hired = date(2019, 1, 1)
    assert _increments(_run(_STAFF, hired, month=6)) == Decimal("72.81")
    assert _increments(_run(_STAFF, hired, _PLAN, month=6)) == Decimal("48.54")
    late = date(2022, 6, 1)
    assert _increments(_run(_STAFF, late, _PLAN, month=6)) == 0
    assert _increments(_run(_STAFF, late, _FUNDED, month=6)) == Decimal("24.27")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_increments_of_a_driver_of_a_plan() -> None:
    """Three increments are 74.37, two 49.58."""
    hired = date(2019, 1, 1)
    assert _increments(_run(_DRIVER, hired, month=6)) == Decimal("74.37")
    assert _increments(_run(_DRIVER, hired, _PLAN, month=6)) == Decimal("49.58")
    assert _increments(_run(_DRIVER, hired, _FUNDED, month=6)) == Decimal("49.58")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_impiegati_of_the_warehouses_in_service_in_1975() -> None:
    """25 days a year; 22 for the others, 26 for all on a week of six days."""

    def days(
        hired: date,
        category: WorkerCategory,
        *,
        legacy: bool = True,
        week: int | None = None,
    ) -> Decimal:
        run = _run(
            _STAFF,
            hired,
            legacy=legacy,
            earned=_KEPT,
            category=category,
            week_days=week,
        )
        return _yearly(run)["ferie"]

    last = date(1975, 4, 1)
    assert days(last, WorkerCategory.IMPIEGATO) == 25
    assert days(date(1975, 4, 2), WorkerCategory.IMPIEGATO) == 22
    assert days(last, WorkerCategory.OPERAIO) == 22
    assert days(last, WorkerCategory.IMPIEGATO, week=6) == 26
    assert days(last, WorkerCategory.IMPIEGATO, legacy=False) == 22


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_frozen_increments_of_the_warehouses() -> None:
    """Fifteen increments of 41.32 in all, as the payslip prints them."""
    result = _run(_STAFF, date(1974, 5, 1), legacy=True, earned=_KEPT)
    assert _increments(result) == Decimal("41.32")
    assert "frozen_increments_unknown" not in {i.code for i in result.issues}


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_frozen_increments_are_asked() -> None:
    """The staff in service on 30 December 1983, in the warehouses alone."""

    def asked(hired: date, *, legacy: bool) -> bool:
        issues = _run(_STAFF, hired, legacy=legacy).issues
        return "frozen_increments_unknown" in {i.code for i in issues}

    assert asked(date(1983, 12, 30), legacy=True)
    assert not asked(date(1983, 12, 31), legacy=True)
    assert not asked(date(1983, 12, 30), legacy=False)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_frozen_increments_of_a_driver() -> None:
    """41.32 stated, or the run asks for it."""
    hired = date(1974, 5, 1)
    stated = _run(_DRIVER, hired, legacy=True, earned=_KEPT)
    assert _increments(stated) == Decimal("41.32")
    codes = {i.code for i in _run(_DRIVER, hired, legacy=True).issues}
    assert "frozen_increments_unknown" in codes
