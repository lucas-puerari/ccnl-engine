"""The terms that change inside a month: where the split falls, and on whom.

Every run is March 2026, paid on the 18th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.month import services
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()
_POSTAL = "servizi-postali-appalto-fise"
_UNIMATICA = "informatica-pmi-unimatica"


def _context(ccnl_id: str, level: str, **facts: object) -> RunContext:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 18),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, _REPO, bundled_policies())


def _apprentice_context(
    ends: date | None, left: date | None = None, months: int = 35
) -> RunContext:
    """Return a Commercio apprentice hired in April 2023, on a 36-month track.

    Returns:
        The context of March 2026.
    """
    apprentice = Apprentice(
        months,
        track="livelli_2_5",
        training_ends_on=ends,
        suspension_days=(),
        hired_on_unemployment_benefit=False,
    )
    return _context(
        "commercio-confcommercio",
        "4",
        contract_type=apprentice,
        employment_period=EmploymentPeriod(date(2023, 3, 16), left),
    )


@pytest.mark.parametrize(
    ("ends", "left", "last_day"),
    [
        (date(2026, 3, 15), None, date(2026, 3, 15)),
        (date(2026, 3, 1), None, date(2026, 3, 1)),
        (date(2026, 3, 31), None, None),
        (date(2026, 1, 15), None, None),
        (date(2026, 3, 15), date(2026, 3, 15), None),
        (date(2026, 3, 15), date(2026, 3, 10), None),
    ],
    ids=[
        "inside",
        "on-the-first",
        "on-the-last",
        "before-the-month",
        "leaving-with-the-training",
        "leaving-before-its-end",
    ],
)
def test_only_an_end_with_days_after_it_splits_the_month(
    ends: date, left: date | None, last_day: date | None
) -> None:
    """D.Lgs. 81/2015 art. 42 c. 4: notice is still of the apprenticeship."""
    ctx = _apprentice_context(ends, left)
    assert (
        services.training_end_in_month(ctx.request, ctx.contract, RunKind.REGULAR)
        == last_day
    )


def test_an_end_dated_from_the_hire_splits_its_month_before_the_count_does() -> None:
    """36 months from 16 March 2023 end on 15 March 2026, 35 counted so far."""
    ctx = _apprentice_context(None)
    assert [day for day, _ in ctx.month_chains.stretches] == [
        date(2026, 3, 1),
        date(2026, 3, 16),
    ]


def test_the_days_after_the_training_keep_the_category() -> None:
    """Multiservizi operaio: the one scatto of 60 months, once qualified."""
    ccnl = _REPO.load_ccnl("multiservizi-anip")
    rules = ccnl.parameters.seniority_increments
    ctx = _context(
        "multiservizi-anip",
        "2",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(35, training_ends_on=date(2026, 3, 15)),
        employment_period=EmploymentPeriod(date(2021, 3, 1)),
        seniority=SeniorityFact(
            months=60,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=date(2026, 3, 1),
        ),
    )
    (_, _), (_, after) = ctx.month_chains.stretches
    amounts = rules.amount_by_level_by_category[WorkerCategory.OPERAIO]
    assert after.seniority == amounts["2"].value_at(date(2026, 3, 1))


def test_a_promotion_in_the_month_shares_the_scatti_of_the_category() -> None:
    """Postal operaio from 4 to 3 on 16 March: each stretch has his scatto."""
    rules = _REPO.load_ccnl(_POSTAL).parameters.seniority_increments
    amounts = rules.amount_by_level_by_category[WorkerCategory.OPERAIO]
    ctx = _context(
        _POSTAL,
        "3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2021, 3, 1)),
        seniority=SeniorityFact(
            months=60,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=date(2026, 3, 1),
            promotion=SeniorityPromotion(date(2026, 3, 16), "4"),
        ),
    )
    old, new = (amounts[code].value_at(date(2026, 3, 1)) for code in ("4", "3"))
    assert min(old, new) <= ctx.month_chains.month.seniority <= max(old, new)
    assert ctx.month_chains.month.seniority > 0


def _duties(
    *, weekly: int | None = None, first: int = 28, segments: tuple[int, ...] = ()
) -> RunContext:
    """Return Unimatica level 3 on the duties of level 5 from ``first`` to 31 March.

    Returns:
        The context.
    """
    levels = _REPO.load_ccnl(_UNIMATICA).levels
    contract, higher = levels[2].code, levels[4].code
    hours: dict[str, object] = {}
    if weekly is not None:
        hours["weekly_hours"] = WeeklyHours(Decimal(weekly))
        hours["full_time_weekly_hours"] = WeeklyHours(Decimal(40))
    if segments:
        hours["month_segments"] = tuple(
            MonthSegment(date(2026, 3, day), contract, WeeklyHours(Decimal(h)))
            for day, h in zip((1, 16), segments, strict=True)
        )
    return _context(
        _UNIMATICA,
        contract,
        higher_duties=(HigherDuties(higher, date(2026, 3, first), date(2026, 3, 31)),),
        **hours,
    )


def test_the_duties_after_the_payment_date_are_in_the_month() -> None:
    """Art. 37: the month pays them, though it is paid on the 18th."""
    ctx = _duties()
    without = _context(_UNIMATICA, ctx.request.level_code).month_chains.month
    month = ctx.month_chains.month
    assert month.base + month.allowances_total > without.base + without.allowances_total


@pytest.mark.parametrize(
    ("first", "segments"),
    [(1, ()), (28, ()), (28, (20, 20))],
    ids=["whole-month", "end-of-month", "by-stretches"],
)
def test_the_full_time_chain_of_a_part_time_prices_full_time_duties(
    first: int, segments: tuple[int, ...]
) -> None:
    """The chain at full time is that of a worker of 40 hours, duties and all."""
    part = _duties(weekly=20, first=first, segments=segments).month_chains.full_time
    full = _duties(first=first).month_chains.full_time
    assert (part.base, part.allowances_total) == (full.base, full.allowances_total)


def test_each_stretch_is_priced_at_its_own_level() -> None:
    """Commercio level 5 up to 15 March, level 4 from the 16th."""
    ccnl = _REPO.load_ccnl("commercio-confcommercio")
    ctx = _context(
        "commercio-confcommercio",
        "4",
        month_segments=(
            MonthSegment(date(2026, 3, 1), "5"),
            MonthSegment(date(2026, 3, 16), "4"),
        ),
    )
    assert [c.base for _, c in ctx.month_chains.stretches] == [
        ccnl.level_by_code(code).base_salary.value_at(date(2026, 3, 1))
        for code in ("5", "4")
    ]
