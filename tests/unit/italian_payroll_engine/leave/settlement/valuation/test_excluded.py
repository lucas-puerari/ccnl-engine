"""The allowances a CCNL leaves out of the pay of the leave not taken.

Funzioni locali 2022-2024 art. 28 c. 18 prices a day on the pay of art. 74
c. 2 c, without the compartment allowance.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.settlement.valuation.services import (
    _exit_hours_shares,
    _in_basis,
    _settlement_terms,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.leave.types import LeaveBucket

_D = Decimal
_MODULE = "italian_payroll_engine.leave.settlement.valuation.services."


def _allowance(code: str, *, tfr: bool = True) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=_D(1)
                ),
            )
        ),
        individual=True,
        tfr_relevant=tfr,
    )


_KEPT = (_allowance("kept", tfr=False), _D(30))
_OUT = (_allowance("out", tfr=False), _D(200))
_CHAIN = MonthlyPayChain(_D(2000), _D(20), (_KEPT, _OUT))
_BASIS = LeaveTermination(
    ferie_divisor=_D(26),
    permits_hourly=False,
    excluded=("other", "out"),
    provenance=RuleProvenance.model_validate({"status": "assumed"}),
)
_RULES = LeaveRules(default_annual_days=_D(26), termination=_BASIS)


def test_only_the_named_codes_leave_the_pay() -> None:
    """Base, seniority and the other allowance stay."""
    assert _in_basis(_CHAIN, _RULES) == MonthlyPayChain(_D(2000), _D(20), (_KEPT,))


@pytest.mark.parametrize(
    "rules",
    [
        None,
        LeaveRules(default_annual_days=_D(26)),
        _RULES.model_copy(
            update={"termination": _BASIS.model_copy(update={"excluded": ()})}
        ),
    ],
    ids=["no-rules", "no-basis", "no-code"],
)
def test_the_whole_pay_stays_without_a_named_code(rules: LeaveRules | None) -> None:
    """The other contracts keep the same pay, object included."""
    assert _in_basis(_CHAIN, rules) is _CHAIN


def test_the_basis_reaches_every_amount_of_the_terms() -> None:
    """2,000 + 20 + 30: the 200 left out is in no pay and in no TFR share."""
    terms = _settlement_terms(
        replace(run_context(month=6), month_chains=MonthChains(_CHAIN, _CHAIN)),
        LeaveTerms(_RULES, "test", "1"),
    )
    assert terms.monthly_pay == _D(2050)
    assert terms.outside_tfr == _D(30)
    assert terms.full_time_hours_pay == _D(2050)
    assert terms.full_time_hours_outside_tfr == _D(30)


@pytest.mark.parametrize("changed", [False, True])
def test_the_floor_of_the_days_compares_the_same_basis(
    monkeypatch: pytest.MonkeyPatch, *, changed: bool
) -> None:
    """A change of hours reads every stretch without the amount left out.

    Two stretches at 2,000 and 1,000, a month of 1,500 and a full time of 2,000
    at half the hours: 30 is kept on each (15 at half time), 200 never counts.
    """

    def chain(pay: int) -> MonthlyPayChain:
        return MonthlyPayChain(_D(pay), _D(0), (_KEPT, _OUT))

    stretches = ((date(2026, 6, 1), chain(2000)), (date(2026, 6, 16), chain(1000)))
    chains = MonthChains(chain(1500), chain(2000), stretches)
    ctx = replace(
        run_context(
            month=6,
            weekly_hours=WeeklyHours(_D(20)),
            full_time_weekly_hours=WeeklyHours(_D(40)),
        ),
        month_chains=chains,
    )
    seen: list[tuple[object, ...]] = []

    def floor(*args: object) -> dict[LeaveBucket, Decimal]:
        seen.append(args[1:])
        return {}

    monkeypatch.setattr(_MODULE + "ferie_share", floor)
    monkeypatch.setattr(_MODULE + "hours_changes", lambda _: changed)
    _exit_hours_shares(ctx, LeaveTerms(_RULES, "test", "1"), LeaveAccount(), _D(1030))

    pays = [_D(2030), _D(1030)]
    assert seen[0] == (_D(1030), _D(1530), pays)
    assert seen[1:] == ([(_D(1030), _D(1015), pays)] if changed else [])


@pytest.mark.parametrize(
    ("prorated", "hours", "pay"),
    [(True, 8, 2050), (True, 4, 1025), (False, 8, None)],
    ids=["whole-days", "half-days", "no-clause"],
)
def test_a_day_of_three_a_week_is_priced_without_the_named_codes(
    *, prorated: bool, hours: int, pay: int | None
) -> None:
    """Three days of five: a whole day is a full-time day, a half one its half.

    The full-time month is 2,000 + 20 + 30, the 200 named apart.
    """
    days = (_D(hours),) * 3 + (_D(0),) * 4
    run = run_context(
        month=6,
        weekly_hours=WeeklyHours(_D(3 * hours)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
        work_pattern=WorkPattern(weekday_hours=days),
    )
    rules = _RULES.model_copy(update={"vertical_week_prorated": prorated})
    terms = _settlement_terms(
        replace(run, month_chains=MonthChains(_CHAIN, _CHAIN)),
        LeaveTerms(rules, "test", "1"),
    )
    assert terms.vertical_ferie_pay == (None if pay is None else _D(pay))
