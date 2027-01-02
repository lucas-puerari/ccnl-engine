"""Direct checks of when daily earnings require attendance facts."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.compensation.presence.validators import presence_issues
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req
from tests.unit.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)

_RATE = hourly_cases._series("7.25")
_WORK = DailyPresenceAllowance(code="work", description="Work", rate=_RATE)
_SITE = DailyPresenceAllowance(
    code="site", description="Site", rate=_RATE, day_kind="site", role="outdoor"
)
_ELIGIBLE = DailyPresenceAllowance(
    code="eligible", description="Eligible", rate=_RATE, day_kind="eligible"
)
_FERIE = DailyPresenceAllowance(
    code="ferie",
    description="Leave",
    rate=_RATE,
    day_kind="ferie",
    ferie_from=date(2026, 1, 1),
)
_DECLARED = DailyPresenceAllowance(
    code="declared", description="Certified", rate=_RATE, day_kind="declared"
)
_DUTY = DailyPresenceAllowance(
    code="duty", description="Duty", rate=_RATE, duty_floor=Decimal("0.5")
)


@pytest.mark.parametrize(
    ("rules", "roles", "kind", "stated", "expected"),
    [
        (
            (_WORK, _DUTY, _SITE),
            frozenset({"outdoor"}),
            RunKind.REGULAR,
            None,
            ("presence_days", "cash_duty_days", "site_presence_days"),
        ),
        (
            (_WORK, _DUTY, _SITE),
            frozenset({"outdoor"}),
            RunKind.REGULAR,
            "presence_days",
            ("cash_duty_days", "site_presence_days"),
        ),
        (
            (_WORK, _DUTY, _SITE),
            frozenset({"outdoor"}),
            RunKind.REGULAR,
            "cash_duty_days",
            ("presence_days", "site_presence_days"),
        ),
        (
            (_WORK, _DUTY, _SITE),
            frozenset({"outdoor"}),
            RunKind.REGULAR,
            "site_presence_days",
            ("presence_days", "cash_duty_days"),
        ),
        (
            (_ELIGIBLE,),
            frozenset(),
            RunKind.REGULAR,
            None,
            ("allowance_eligible_days",),
        ),
        ((_ELIGIBLE,), frozenset(), RunKind.REGULAR, "allowance_eligible_days", ()),
        ((_FERIE,), frozenset(), RunKind.REGULAR, None, ()),
        (
            (_WORK, _DECLARED),
            frozenset(),
            RunKind.REGULAR,
            None,
            ("presence_days", "qualifying_presence_days"),
        ),
        ((_DECLARED,), frozenset(), RunKind.REGULAR, "qualifying_presence_days", ()),
        ((_DUTY,), frozenset(), RunKind.REGULAR, None, ("cash_duty_days",)),
        ((_WORK,), frozenset(), RunKind.REGULAR, None, ("presence_days",)),
        ((_WORK,), None, RunKind.REGULAR, None, ()),
        ((_WORK,), frozenset(), RunKind.THIRTEENTH, None, ()),
        ((_SITE,), frozenset(), RunKind.REGULAR, None, ()),
        (
            (_WORK.model_copy(update={"eligible_levels": frozenset({"C2"})}),),
            frozenset(),
            RunKind.REGULAR,
            None,
            (),
        ),
        (
            (_WORK.model_copy(update={"eligible_levels": frozenset({"C3"})}),),
            frozenset(),
            RunKind.REGULAR,
            None,
            ("presence_days",),
        ),
        (
            (_WORK.model_copy(update={"hired_after": date(2026, 1, 2)}),),
            frozenset(),
            RunKind.REGULAR,
            None,
            (),
        ),
        (
            (
                _WORK.model_copy(
                    update={
                        "rate": TimeSeries(
                            periods=(
                                ValidityPeriod(
                                    valid_from=date(2026, 4, 1),
                                    valid_until=date(2026, 5, 1),
                                    value=None,
                                    gap_kind=SalaryGapKind.NOT_APPLICABLE,
                                ),
                                ValidityPeriod(
                                    valid_from=date(2026, 5, 1),
                                    valid_until=None,
                                    value=Decimal(8),
                                ),
                            )
                        )
                    }
                ),
            ),
            frozenset(),
            RunKind.REGULAR,
            None,
            (),
        ),
    ],
)
def test_only_applicable_unknown_counts(
    rules: tuple[DailyPresenceAllowance, ...],
    roles: frozenset[str] | None,
    kind: RunKind,
    stated: str | None,
    expected: tuple[str, ...],
) -> None:
    """A stated zero is known; inactive rules cannot ask for facts."""
    ctx = build_context(_req(4), bundled_repository(), bundled_policies())
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(update={"daily_presence_allowances": rules})
    request = replace(
        ctx.request,
        roles=roles,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        presence_days=0 if stated == "presence_days" else None,
        cash_duty_days=() if stated == "cash_duty_days" else None,
        allowance_eligible_days=0 if stated == "allowance_eligible_days" else None,
        site_presence_days=0 if stated == "site_presence_days" else None,
        qualifying_presence_days={"declared": Decimal(0)}
        if stated == "qualifying_presence_days"
        else None,
    )
    ctx = replace(
        ctx,
        request=request,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
        payment=replace(ctx.payment, run_id=replace(ctx.payment.run_id, kind=kind)),
    )
    issues = presence_issues(ctx)
    assert tuple(issue.fact for issue in issues) == expected
    assert tuple(issue.code for issue in issues) == tuple(
        f"{fact}_unknown" for fact in expected
    )
    assert all(
        (issue.capability, issue.status, issue.cause, issue.blocks)
        == ("base_salary", CalculationStatus.INCOMPLETE, IssueCause.FACT, True)
        for issue in issues
    )
