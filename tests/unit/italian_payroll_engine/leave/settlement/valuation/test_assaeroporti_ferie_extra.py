"""Assaeroporti G24 c. 4: the daily allowance on the residual ferie at the end.

The settlement terms of a run carry the allowance the worker's roles select,
from 1 July 2025: 5.73 on rotating shifts, 6.97 otherwise (no role stated).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.settlement.valuation.services import _settlement_terms
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from tests.unit.italian_payroll_engine.builders import _series

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("trasporto-aereo-assaeroporti")
_RESOLVER = load_policy_resolver()
_SHIFT = "rotating_shift_h16_h24"
_PAID = Allowance.model_validate({
    "code": "A",
    "description": "A",
    "monthly": _series("40.00"),
})
_EDR = _PAID.model_copy(update={"code": "EDR", "indemnity_relevant": False})


def _ctx(
    competence: date,
    roles: frozenset[str] | None,
    period: EmploymentPeriod | None = None,
) -> RunContext:
    request = SimpleNamespace(
        held_roles=roles or frozenset(),
        roles=roles,
        hourly_pay_elements=Decimal("1.50"),
        weekly_hours=None,
        full_time_weekly_hours=None,
        level_code="9",
        agreed_diaria_average=None,
        shift_premium_average=None,
        supplementary_average=None,
        employment_period=period,
        employer=SimpleNamespace(subsector=None),
    )
    contract = SimpleNamespace(
        ccnl=_CCNL,
        tctx=SimpleNamespace(competence=competence, payment=date(2026, 1, 27)),
    )
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("60.00"),
        allowances=((_PAID, Decimal("40.00")), (_EDR, Decimal("22.86"))),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=contract,
            request=request,
            regular_chain=chain,
            month_chains=MonthChains(chain, chain),
            cp=CompetencePeriod(year=competence.year, month=competence.month),
            run_id="run-x",
            resolver=_RESOLVER,
            policy_context=PolicyContext(year=competence.year, as_of=competence),
        ),
    )


@pytest.mark.parametrize(
    ("competence", "roles", "extra"),
    [
        (date(2025, 7, 1), None, Decimal("6.97")),
        (date(2025, 7, 1), frozenset(), Decimal("6.97")),
        (date(2025, 7, 1), frozenset({_SHIFT}), Decimal("5.73")),
        (date(2025, 6, 30), None, Decimal(0)),
        (date(2025, 6, 30), frozenset({_SHIFT}), Decimal(0)),
        (date(2026, 12, 1), frozenset({"other"}), Decimal("6.97")),
    ],
)
def test_the_ferie_day_extra_follows_role_and_date(
    competence: date, roles: frozenset[str] | None, extra: Decimal
) -> None:
    """Shift 5.73, non-shift 6.97, nothing before July 2025."""
    terms = LeaveTerms(None, "ccnl/x", "1")

    settlement = _settlement_terms(_ctx(competence, roles), terms)

    assert settlement.ferie_day_extra == extra


def test_the_other_terms_come_from_the_context() -> None:
    """Pay, divisor (G-part 173), period, payment, tag and policy are the run's.

    The pay is 2000 + 60 + 40: the allowance not indemnity_relevant (22.86)
    stays out.
    """
    ctx = _ctx(date(2026, 3, 1), None)
    terms = LeaveTerms(None, "ccnl/x", "1")

    settlement = _settlement_terms(ctx, terms)

    assert settlement.leave is terms
    assert settlement.monthly_pay == Decimal("2100.00")
    assert settlement.hourly_divisor == Decimal(173)
    assert settlement.hourly_pay_elements == Decimal("1.50")
    assert settlement.part_time_ratio is None
    assert settlement.competence_period == CompetencePeriod(year=2026, month=3)
    assert settlement.payment_date == date(2026, 1, 27)
    assert settlement.tag == "run-x"
    assert settlement.resolver is _RESOLVER
    assert settlement.context == PolicyContext(year=2026, as_of=date(2026, 3, 1))
    assert settlement.recover_excess is None
    assert settlement.premiums == {}


@pytest.mark.parametrize("recover", [True, False, None])
def test_the_choice_on_the_ferie_in_excess_is_the_employers(
    recover: bool | None,
) -> None:
    """The settlement reads it from the employment period as stated."""
    period = EmploymentPeriod(date(2025, 1, 1), recover_excess_ferie=recover)
    ctx = _ctx(date(2026, 3, 1), None, period)

    settlement = _settlement_terms(ctx, LeaveTerms(None, "ccnl/x", "1"))

    assert settlement.recover_excess is recover
