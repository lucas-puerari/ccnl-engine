"""The context of a run keeps the pay of each stretch of its month.

Commercio, paga base without the allowances: 1,136.07 at level 5, 1,257.46 at
level 4 in July 2026.  Assofarm level 4: 1,522.17 a month in the last phase of
the apprenticeship, 1,652.61 at the level attained, in January 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import chain_gross
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.change.stretch.models import MonthChains

_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))


def _chains(
    month: int,
    ccnl_id: str = "commercio-confcommercio",
    *,
    contract: Apprentice | Permanent | None = None,
    seniority: SeniorityFact | None = None,
    segments: tuple[MonthSegment, ...] = (),
    level: str = "4",
    category: WorkerCategory | None = None,
    hours: WeeklyHours = _FULL,
) -> MonthChains:
    """Return the chains of a month of a worker hired in 2023.

    Returns:
        The ``month_chains`` of the context of its regular run.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 28),
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        opening_state=PeriodState.zero(),
        roles=frozenset(),
        contract_type=contract or Permanent(),
        seniority=seniority,
        weekly_hours=segments[-1].weekly_hours if segments else hours,
        full_time_weekly_hours=_FULL,
        month_segments=segments,
        employment_period=EmploymentPeriod(date(2023, 1, 1)),
    )
    context = build_context(request, bundled_repository(), bundled_policies())
    chains = context.month_chains
    assert context.regular_chain is chains.month
    assert context.full_time_chain is chains.full_time
    return chains


def test_a_month_without_a_change() -> None:
    """One pay all the month, no stretch."""
    assert _chains(7).stretches == ()


def test_a_promotion_inside_the_month() -> None:
    """The level before from the first of the month, the new one from its day."""
    promoted = SeniorityFact(
        24,
        date(2026, 1, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 7, 16), "5"),
    )
    chains = _chains(7, seniority=promoted)

    assert [(day, chain.base) for day, chain in chains.stretches] == [
        (date(2026, 7, 1), Decimal("1136.07")),
        (date(2026, 7, 16), Decimal("1257.46")),
    ]
    assert [c.base for c in chains.full_stretches] == [
        Decimal("1136.07"),
        Decimal("1257.46"),
    ]
    assert chains.segments == (
        MonthSegment(date(2026, 7, 1), "5", _FULL),
        MonthSegment(date(2026, 7, 16), "4", _FULL),
    )


def test_the_training_ends_inside_the_month() -> None:
    """The pay of the apprentice, then the one of the level attained."""
    contract = Apprentice(
        36, training_ends_on=date(2026, 1, 14), hired_on_unemployment_benefit=False
    )
    chains = _chains(1, "farmacie-municipalizzate-assofarm", contract=contract)

    assert [(day, chain_gross(chain)) for day, chain in chains.stretches] == [
        (date(2026, 1, 1), Decimal("1522.17")),
        (date(2026, 1, 15), Decimal("1652.61")),
    ]
    assert [chain_gross(c) for c in chains.full_stretches] == [
        Decimal("1522.17"),
        Decimal("1652.61"),
    ]
    assert chains.segments == (
        MonthSegment(date(2026, 1, 1), "4", _FULL),
        MonthSegment(date(2026, 1, 15), "4", _FULL),
    )


def test_the_stretches_of_the_hours() -> None:
    """Half the paga base from the 16th; the full-time chain does not change."""
    segments = (
        MonthSegment(date(2026, 7, 1), "4", _FULL),
        MonthSegment(date(2026, 7, 16), "4", _HALF),
    )
    chains = _chains(7, segments=segments)

    assert [(day, chain.base) for day, chain in chains.stretches] == [
        (date(2026, 7, 1), Decimal("1257.46")),
        (date(2026, 7, 16), Decimal("628.73")),
    ]
    assert chains.full_time.base == Decimal("1257.46")
    assert [c.base for c in chains.full_stretches] == [Decimal("1257.46")] * 2
    assert chains.segments == segments


def test_the_training_of_a_part_time_worker() -> None:
    """At 20 hours of 40 each stretch is halved, the full-time chain is not.

    Twelve payable days of 27 before the end, 15 after it.
    """
    contract = Apprentice(
        36, training_ends_on=date(2026, 1, 14), hired_on_unemployment_benefit=False
    )
    ccnl_id = "farmacie-municipalizzate-assofarm"
    half = _chains(1, ccnl_id, contract=contract, hours=_HALF)
    full = _chains(1, ccnl_id, contract=contract)

    for (_, part), (_, whole) in zip(half.stretches, full.stretches, strict=True):
        assert abs(part.base * 2 - whole.base) <= Decimal("0.01")
    assert half.full_time == full.month
    assert half.month.base < full.month.base


def test_the_increments_paid_by_category() -> None:
    """Servizi postali art. 35 pays the increments of an operaio of level 4.

    They are the ones of a month without a change, in each stretch, half of
    them at half time, and in the full-time chain.
    """
    seniority = SeniorityFact(72, date(2026, 7, 1), SenioritySource.PAYSLIP)
    segments = (
        MonthSegment(date(2026, 7, 1), "4", _FULL),
        MonthSegment(date(2026, 7, 16), "4", _HALF),
    )
    ccnl_id, operaio = "servizi-postali-appalto-fise", WorkerCategory.OPERAIO
    whole = _chains(7, ccnl_id, seniority=seniority, category=operaio).month
    chains = _chains(
        7, ccnl_id, seniority=seniority, category=operaio, segments=segments
    )

    assert whole.seniority > 0
    assert chains.stretches[0][1].seniority == whole.seniority
    assert chains.full_time.seniority == whole.seniority
