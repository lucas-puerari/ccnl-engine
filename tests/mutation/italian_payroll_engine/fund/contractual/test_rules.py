"""The contractual fund contribution of one run, and what it read.

A clause of 10.00 a month at level 4, 2.00 more for a worker not enrolled
voluntarily, 0.50 an ordinary hour for the operai (0.30 for an
apprentice).  Each run reports the amount with the series and the key of
the clause it read, so the decision and the limitation name them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.fund.contractual.rules import (
    PARTIAL_VARIANT,
    ContractualRun,
    contractual_run,
)
from italian_payroll_engine.pension_fund.inputs import NoPensionFund
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.fund.models import ContractualFundContribution
    from italian_payroll_engine.period.context.services import RunContext


def _series(amount: str) -> TimeSeries:
    return cast("TimeSeries", SimpleNamespace(value_at=lambda _: Decimal(amount)))


_MONTHLY, _NOT_ENROLLED = _series("10.00"), _series("2.00")
_HOURLY, _APPRENTICE_HOURLY = _series("0.50"), _series("0.30")


def _spec(**fields: object) -> ContractualFundContribution:
    values: dict[str, object] = {
        "extra_months": False,
        "categories": None,
        "hourly_categories": None,
        "monthly_by_level": {"4": _MONTHLY},
        "not_enrolled_monthly": _NOT_ENROLLED,
        "apprentice_monthly": None,
        "hourly_by_level": {"4": _HOURLY},
        "apprentice_hourly": _APPRENTICE_HOURLY,
        "minimum_days_in_month": None,
        "whole_in_partial_month": False,
        "part_time_proportional": None,
        "deferral": None,
        "permanent_only": False,
    }
    values.update(fields)
    return cast("ContractualFundContribution", SimpleNamespace(**values))


def _ctx(
    spec: ContractualFundContribution,
    *,
    kind: RunKind = RunKind.REGULAR,
    contract: object | None = None,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
    hours: Decimal | None = None,
    partial: bool = False,
    weekly: int | None = None,
    months: int = 6,
) -> RunContext:
    request = SimpleNamespace(
        contract_type=contract or Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=None,
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=None if weekly is None else WeeklyHours(Decimal(40)),
        ordinary_hours_worked=None if hours is None else SimpleNamespace(value=hours),
    )
    contract_ = SimpleNamespace(
        ccnl=SimpleNamespace(
            parameters=SimpleNamespace(contractual_fund_contribution=spec),
            meta=SimpleNamespace(ccnl_id="ccnl"),
        ),
        level=SimpleNamespace(code="4"),
        tctx=SimpleNamespace(competence=date(2026, 3, 1)),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=contract_,
            request=request,
            run_kind=kind,
            worker_category=category,
            proration=SimpleNamespace(posts_pay=True, partial=partial),
            accrual=SimpleNamespace(months=months),
            settlements=(),
        ),
    )


def test_a_month_reads_the_level_and_the_amount_not_enrolled() -> None:
    """10.00 of the level and 2.00 for a worker not enrolled."""
    assert contractual_run(_ctx(_spec())) == ContractualRun(
        Decimal("12.00"), _MONTHLY, key="4", not_enrolled=_NOT_ENROLLED
    )


def test_an_extra_month_pays_its_ratei_of_the_clause() -> None:
    """Six ratei of 12.00: 6.00, with the clause read."""
    ctx = _ctx(_spec(extra_months=True), kind=RunKind.THIRTEENTH)
    assert contractual_run(ctx) == ContractualRun(
        Decimal("6.00"), _MONTHLY, key="4", not_enrolled=_NOT_ENROLLED
    )


def test_an_apprentice_operaio_pays_by_the_hour_of_the_apprentices() -> None:
    """100.4 hours at 0.30: 30 to the euro, under the apprentice key."""
    ctx = _ctx(
        _spec(hourly_categories=frozenset({WorkerCategory.OPERAIO})),
        contract=Apprentice(12),
        category=WorkerCategory.OPERAIO,
        hours=Decimal("100.4"),
    )
    assert contractual_run(ctx) == ContractualRun(
        Decimal(30), _APPRENTICE_HOURLY, key="hourly[apprentice]"
    )


def test_an_operaio_without_hours_names_the_clause_and_the_fact() -> None:
    """No ordinary hours stated: nothing owed, the hourly clause named."""
    ctx = _ctx(
        _spec(hourly_categories=frozenset({WorkerCategory.OPERAIO})),
        category=WorkerCategory.OPERAIO,
    )
    run = contractual_run(ctx)
    assert (run.amount, run.series, run.key) == (Decimal(0), _HOURLY, "hourly[4]")
    assert run.issue is not None
    assert run.issue.code == "contractual_fund_hours_unknown"


def test_a_partial_month_or_a_part_time_without_a_rule_is_a_limitation() -> None:
    """The whole amount, the open limitation of the CCNL traversed."""
    path = frozenset({f"ccnl/{PARTIAL_VARIANT}"})
    assert contractual_run(_ctx(_spec(), partial=True)).paths == path
    assert contractual_run(_ctx(_spec(), weekly=20)).paths == path
    whole = _spec(whole_in_partial_month=True)
    assert contractual_run(_ctx(whole, partial=True)).paths == frozenset()
    assert contractual_run(_ctx(_spec())).paths == frozenset()
