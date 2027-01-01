"""An advance on the TFR: what it pays, what it takes off and what it refuses.

Lavoro domestico convivente, level BS in 2026, hired on 1 January 2025, a
fund of 1000 at 31 December 2025: a month accrues 1253.19 / 13.5 = 92.83
(art. 41 c. 1) and the worker may ask once a year for 70% of the TFR accrued
(art. 41 c. 2).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
)
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    TfrAdvancePaid,
    TfrFundBalance,
    WeeklyHours,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.advance.services import pay_tfr
from italian_payroll_engine.severance.revaluation.rules import YEAR_END, revalue
from tests.integration.italian_payroll_engine.severance.revaluation.test_services import (  # noqa: E501
    _with_december,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = "lavoro-domestico-convivente"
_OPEN = EmploymentPeriod(date(2025, 1, 1))
_FUND = TfrFundBalance(2025, Decimal(1000))
_QUOTA = Decimal("92.83")


def _event(month: int, amount: str) -> TfrAdvanceEvent:
    return TfrAdvanceEvent(date(2026, month, 20), Decimal(amount))


def _request(month: int, *events: Any, **kwargs: Any) -> PeriodCalculationRequest:  # noqa: ANN401
    kwargs.setdefault("ccnl_id", _CCNL)
    kwargs.setdefault("level_code", "BS")
    kwargs.setdefault("employment_period", _OPEN)
    kwargs.setdefault("tfr_fund", _FUND)
    kwargs.setdefault("weekly_hours", WeeklyHours(Decimal(54)))
    kwargs.setdefault("contributable_hours", ContributableHours(Decimal(234)))
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        employer=EmployerProfile(headcount=Headcount(1)),
        seniority=new_hire(2025),
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=month, year=2026),
        events=events,
        **kwargs,
    )


def _context(**work_rules: Any) -> RunContext:  # noqa: ANN401
    ctx = build_context(
        _request(1, _event(1, "1000"), _event(1, "10")),
        bundled_repository(),
        bundled_policies(),
    )
    rules = ctx.contract.ccnl.work_rules
    assert rules is not None
    changed = rules.model_copy(update=work_rules) if work_rules else None
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": changed})
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


@pytest.mark.parametrize("work_rules", [{}, {"tfr_advance": None}])
def test_a_ccnl_without_the_clause_bounds_nothing(work_rules: dict[str, Any]) -> None:
    """Only the TFR accrued bounds the advances: no notice and no source."""
    effect = pay_tfr(_context(**work_rules), _QUOTA, run_to_pension_fund=False)

    assert effect.issues == ()
    assert [d.source for d in effect.decisions] == [None, None]
    assert "max_share" not in effect.decisions[0].inputs


def test_a_clause_may_allow_more_than_one_a_year() -> None:
    """Without the yearly bound the second advance has no notice of its own."""
    source = bundled_repository().load_ccnl(_CCNL).work_rules
    assert source is not None
    assert source.tfr_advance is not None
    rule = source.tfr_advance.model_copy(
        update={"once_a_year": False, "max_share": Decimal(1)}
    )
    effect = pay_tfr(_context(tfr_advance=rule), _QUOTA, run_to_pension_fund=False)

    assert effect.issues == ()


def test_a_month_of_falling_prices_is_not_computed() -> None:
    """No source says how a negative rate applies, to an advance either."""
    rules = _with_december("103.7").load_year_rules(2026, TaxSector.INDUSTRIA, 50)
    revaluation = rules.tfr_revaluation
    assert revaluation is not None
    index = revaluation.price_index
    falling = revaluation.model_copy(
        update={
            "price_index": index.model_copy(
                update={"monthly": (Decimal(90), *index.monthly[1:])}
            )
        }
    )
    paid = (TfrAdvancePaid(date(2026, 1, 20), Decimal(700)),)

    result = revalue(YEAR_END, Decimal(1000), falling, 2026, advances=paid)

    assert (result.reason, result.amount) == ("negative_rate", None)
