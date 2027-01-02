"""The notice of an extra month at a level begun after the month of its pay."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
from italian_payroll_engine.compensation.payment_day.validators import later_level_issue
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_RULE = ExtraMonthPay(
    kind="thirteenth",
    month=11,
    provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
)
_RUN = PayrollRun.thirteenth(2026, 12)
_LATER = date(2026, 12, 1)


def _ctx(
    started: date | None,
    run: PayrollRun = _RUN,
    hired: date = date(2020, 1, 1),
) -> RunContext:
    request = SimpleNamespace(
        run=run,
        employment_period=EmploymentPeriod(hired),
        level_started_on=started,
        level_code="3",
    )
    parameters = SimpleNamespace(extra_month_pay=(_RULE,))
    contract = SimpleNamespace(ccnl=SimpleNamespace(parameters=parameters))
    return cast("RunContext", SimpleNamespace(request=request, contract=contract))


def test_a_level_of_december_is_noticed() -> None:
    """The thirteenth is the pay of November."""
    issue = later_level_issue(_ctx(_LATER))

    assert issue is not None
    assert issue.code == "extra_month_level_after_its_pay"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "level_started_on"
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL pays this extra month at the pay of 2026-11 and the level 3 began "
        "on 2026-12-01: state in Employment.level_code the level of that month"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(date(2026, 11, 30)),
        _ctx(None),
        _ctx(_LATER, PayrollRun.regular(2026, 12)),
        _ctx(_LATER, hired=_LATER),
    ],
    ids=["level-of-november", "unstated", "ordinary-run", "hired-in-december"],
)
def test_no_notice_without_a_later_level(ctx: RunContext) -> None:
    """The level of November, an unknown day, another run, a hire of December."""
    assert later_level_issue(ctx) is None
