"""Pay bases and premiums used to value leave settlements."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.hours.models import PeriodHours
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.services import leave_terms
from italian_payroll_engine.leave.settlement.valuation.services import (
    _exit_hours_shares,
    _proportional_chain,
    _settlement_terms,
    _vertical_ferie_pay,
    bank_hour,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_MODULE = "italian_payroll_engine.leave.settlement.valuation.services."
_FIRST = date(2026, 6, 1)
_CHANGE = date(2026, 6, 16)
_FERIE = LeaveBucket.FERIE
_FULL = MonthlyPayChain(_D(2000), _D(0), ())
_NO_RULES = LeaveTerms(None, "test", "1")
_WHOLE_WEEK = WeeklyHours(_D(40))
_HALF_WEEK = WeeklyHours(_D(20))


def _constant(value: int, starts: date = _FIRST) -> TimeSeries:
    """Set a monthly value from the given date.

    Returns:
        A single open-ended period.
    """
    return TimeSeries(
        periods=(ValidityPeriod(valid_from=starts, valid_until=None, value=_D(value)),)
    )


@pytest.mark.parametrize(
    ("account", "shares"),
    [
        (
            LeaveAccount((
                LeaveBalance(
                    _FERIE, 2026, _D(240), _D(0), hours_lots=((_D(120), _D(1)),)
                ),
            )),
            {_FERIE: _D("1.75")},
        ),
        (None, {}),
    ],
    ids=["mixed-lots", "no-account"],
)
def test_exit_pay_floor_does_not_count_an_hours_change_twice(
    account: LeaveAccount | None, shares: dict[LeaveBucket, Decimal]
) -> None:
    """Equal lots are worth 40/20 and 1500/1000; no account means no floor."""
    segments = (
        MonthSegment(_FIRST, "C3", _WHOLE_WEEK),
        MonthSegment(_CHANGE, "C3", _HALF_WEEK),
    )
    ctx = run_context(
        month=6,
        weekly_hours=_HALF_WEEK,
        full_time_weekly_hours=_WHOLE_WEEK,
        month_segments=segments,
    )
    half = _FULL.scaled_for_part_time(_D("0.5"))
    chains = MonthChains(
        MonthlyPayChain(_D(1500), _D(0), ()),
        _FULL,
        ((_FIRST, _FULL), (_CHANGE, half)),
        (_FULL, _FULL),
        segments,
    )

    terms = _settlement_terms(replace(ctx, month_chains=chains), _NO_RULES, account)

    assert terms.hours_shares == shares


@pytest.mark.parametrize(
    ("payment_year", "shares"), [(2026, {_FERIE: _D("0.75")}), (2027, {})]
)
def test_exit_values_lots_at_full_time_without_a_pay_change(
    payment_year: int, shares: dict[LeaveBucket, Decimal]
) -> None:
    """Equal known half-time and unknown lots average 3/4 in their payment year.

    After that year the clause floors both at full pay, so no override remains.
    """
    ctx = run_context(
        month=6,
        weekly_hours=_WHOLE_WEEK,
        full_time_weekly_hours=_WHOLE_WEEK,
        payment_date=date(payment_year, 6, 27),
    )
    leave = LeaveTerms(
        LeaveRules(default_annual_days=_D(24), period_hours=PeriodHours()), "test", "1"
    )
    balance = LeaveBalance(
        _FERIE, 2026, _D(240), _D(0), hours_lots=((_D(120), _D("0.5")),)
    )

    terms = _settlement_terms(ctx, leave, LeaveAccount((balance,)))

    assert terms.hours_shares == shares


@pytest.mark.parametrize("stretches", [False, True])
def test_only_proportional_allowances_enter_the_supplement(*, stretches: bool) -> None:
    """Select the closing full-time chain and leave out flat allowances."""
    flat = Allowance(
        code="flat",
        description="Flat",
        monthly=_constant(500),
        part_time_proportionable=False,
    )
    scaled = Allowance(code="scaled", description="Scaled", monthly=_constant(50))
    allowances = ((flat, _D(500)), (scaled, _D(50)))
    closing = MonthlyPayChain(_D(2000), _D(20), allowances)
    chains = (
        MonthChains(_FULL, _FULL, full_stretches=(_FULL, _FULL, closing))
        if stretches
        else MonthChains(closing, closing)
    )
    ctx = replace(run_context(month=6), month_chains=chains)

    assert _proportional_chain(ctx) == MonthlyPayChain(
        _D(2000), _D(20), ((scaled, _D(50)),)
    )


@pytest.mark.parametrize("stated", [False, True])
def test_the_terms_keep_the_facts_of_the_run(*, stated: bool) -> None:
    """At half time, pay 1000 + 10 seniority + 10 allowance + 3 shift average.

    The allowance and shift average are outside TFR. The full-time hours basis
    includes the EUR 20 allowance and EUR 20 seniority, but not the shift average.
    """
    period = EmploymentPeriod(
        date(2026, 1, 1), recover_excess_ferie=True, leave_cashout_eligible=False
    )
    ctx = run_context(
        "chimica-affini-pmi-unionchimica",
        "D",
        month=6,
        employment_period=period if stated else None,
        weekly_hours=_HALF_WEEK,
        full_time_weekly_hours=_WHOLE_WEEK,
        shift_premium_average=_D(3),
    )
    allowance = Allowance(
        code="individual",
        description="Individual",
        monthly=_constant(20),
        individual=True,
        tfr_relevant=False,
    )
    full = MonthlyPayChain(_D(2000), _D(20), ((allowance, _D(20)),))
    chains = MonthChains(full.scaled_for_part_time(_D("0.5")), full)
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(
        update={
            "hourly_divisor": _constant(173, _FIRST if stated else _CHANGE),
        }
    )
    work = ccnl.work_rules
    assert work is not None
    if not stated:
        # No day-of-leave clause needs the not-yet-active hourly divisor.
        work = work.model_copy(update={"leave_rules": None})
    contract = replace(
        ctx.contract,
        ccnl=ccnl.model_copy(update={"parameters": params, "work_rules": work}),
    )

    terms = _settlement_terms(
        replace(ctx, contract=contract, month_chains=chains), _NO_RULES
    )

    assert terms.hourly_divisor == (_D(173) if stated else None)
    assert terms.leave_cashout_eligible is (False if stated else None)
    assert terms.recover_excess is (True if stated else None)
    assert terms.part_time_ratio == _D("0.5")
    assert terms.monthly_pay == _D(1023)
    assert terms.outside_tfr == _D(13)
    assert terms.full_time_hours_pay == _D(2040)
    assert terms.full_time_hours_outside_tfr == _D(20)
    assert terms.premiums == {}


def _leave_terms(ctx: RunContext) -> LeaveTerms:
    """Read the leave rules of a bundled contract.

    Returns:
        The leave terms used for settlement.
    """
    work = ctx.contract.ccnl.work_rules
    assert work is not None
    assert work.leave_rules is not None
    return LeaveTerms(work.leave_rules, "test", "1")


def test_the_flexibility_premium_comes_from_the_contract_band() -> None:
    """Studi arts. 92 and 95 pay unused flexibility at the 15% band."""
    ctx = run_context("studi-professionali-confprofessioni", "4", month=6)

    assert _settlement_terms(ctx, _leave_terms(ctx)).premiums == {
        LeaveBucket.FLESSIBILITA: _D("0.15")
    }


def test_the_bank_premium_values_the_remaining_hours() -> None:
    """One banked hour at 25% carries three premium twelfths over twelve."""
    ctx = run_context("metalmeccanico-confapi", "4", month=6)
    leave = _leave_terms(ctx)
    assert leave.rules is not None
    assert leave.rules.banked_overtime is not None
    bank = leave.rules.banked_overtime.model_copy(
        update={
            "kind_premiums": {OvertimeKind.WEEKDAY: _D("0.25")},
            "unused_extra": _D(0),
        }
    )
    leave = replace(
        leave, rules=leave.rules.model_copy(update={"banked_overtime": bank})
    )
    balance = LeaveBalance(bank.bucket, 2026, _D(12), _D(0), premium_twelfths=_D(3))

    assert _settlement_terms(ctx, leave, LeaveAccount((balance,))).premiums == {
        LeaveBucket.ROL: _D("0.25")
    }


def test_known_lots_have_a_floor_of_their_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """The floor of the known days is read again at the closing hours."""
    floors = iter([{_FERIE: _D("1.5")}, {_FERIE: _D("1.2")}])
    seen: list[tuple[object, ...]] = []
    passed: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def floor(*args: object) -> dict[LeaveBucket, Decimal]:
        seen.append(args)
        return next(floors)

    def shares(*args: object, **kwargs: object) -> dict[LeaveBucket, Decimal]:
        passed.append((args, kwargs))
        return {}

    monkeypatch.setattr(_MODULE + "ferie_share", floor)
    monkeypatch.setattr(_MODULE + "hours_shares", shares)
    monkeypatch.setattr(_MODULE + "hours_changes", lambda _: True)
    monkeypatch.setattr(_MODULE + "part_time_ratio", lambda _: _D("0.5"))
    monkeypatch.setattr(_MODULE + "run_pay_share", lambda _: _D(0))
    half = _FULL.scaled_for_part_time(_D("0.5"))
    ctx = SimpleNamespace(
        month_chains=MonthChains(half, _FULL, ((_FIRST, _FULL), (_CHANGE, half))),
        request=None,
        cp=SimpleNamespace(year=2026),
        contract=SimpleNamespace(
            tctx=SimpleNamespace(payment=date(2027, 1, 10)),
        ),
    )
    account = LeaveAccount()
    terms = cast("LeaveTerms", SimpleNamespace(period_hours="hours", rules=None))
    assert _exit_hours_shares(cast("RunContext", ctx), terms, account, _D(1000)) == {
        _FERIE: _D("1.5")
    }
    pays = [_D(2000), _D(1000)]
    assert seen == [(account, _D(1000), _D(1000), pays)] * 2
    assert passed == [
        (
            (account, 2026, _D("0.5"), "hours"),
            {
                "unknown_ferie_share": _D("1.5"),
                "known_ferie_share": _D("1.2"),
                "payment_year": 2027,
            },
        )
    ]


@pytest.mark.parametrize(
    ("week", "hours", "expected"),
    [
        (None, _D("0.6"), None),
        (_D("0.6"), _D("0.6"), _D(1000)),
        (_D("0.6"), _D("0.3"), _D(500)),
        (_D("0.8"), None, _D(1250)),
    ],
    ids=["every-day-worked", "whole-days", "half-days", "long-days"],
)
@pytest.mark.parametrize("stretches", [(), ("first", "middle", "last")])
def test_a_vertical_week_values_its_days_by_their_hours(
    monkeypatch: pytest.MonkeyPatch,
    week: Decimal | None,
    hours: Decimal | None,
    expected: Decimal | None,
    stretches: tuple[str, ...],
) -> None:
    """The full-time pay of the last stretch, times the hours of a day."""
    chains = SimpleNamespace(full_stretches=stretches, full_time="whole")
    ctx = SimpleNamespace(request=object(), month_chains=chains)
    read = {"last" if stretches else "whole": _D(1000)}
    rules = LeaveRules(default_annual_days=_D(20))
    monkeypatch.setattr(_MODULE + "vertical_week_ratio", lambda _ctx, _rules: week)
    monkeypatch.setattr(
        _MODULE + "part_time_ratio",
        lambda request: hours if request is ctx.request else None,
    )
    monkeypatch.setattr(
        _MODULE + "_monthly_pay",
        lambda run, chain, used: read[chain] if (run, used) == (ctx, rules) else None,
    )
    assert _vertical_ferie_pay(cast("RunContext", ctx), rules) == expected


_ACCOUNT = LeaveBucket.BANCA_ORE
_TEN_HOURS = LeaveBalance(
    _ACCOUNT, 2026, _D(120), _D(0), premium_twelfths=_D(18), accrual_month=8
)


def test_the_bank_is_valued_at_the_overtime_hour() -> None:
    """Poste level C: 1,957.42 x 14 / 12 over 156, the rateo in the hour."""
    ctx = run_context("poste-italiane-k700", "C", month=12)
    account = LeaveAccount((_TEN_HOURS,))
    terms = leave_terms(ctx)

    found = bank_hour(ctx, account, terms.rules)

    assert list(found) == [_ACCOUNT]
    assert found[_ACCOUNT].divisor == 156
    assert found[_ACCOUNT].monthly.quantize(_D("0.01")) == _D("2283.66")
    settled = _settlement_terms(ctx, terms, account)
    assert settled.hour_bases == found
    assert _settlement_terms(ctx, terms).hour_bases == {}


@pytest.mark.parametrize(
    ("ccnl", "level", "balance"),
    [
        ("poste-italiane-k700", "C", replace(_TEN_HOURS, taken_twelfths=_D(120))),
        ("poste-italiane-k700", "C", LeaveBalance(_FERIE, 2026, _D(120), _D(0))),
        ("autoscuole-unasca", "4", _TEN_HOURS),
        ("poste-italiane-k700", None, _TEN_HOURS),
    ],
    ids=["nothing-left", "other-bucket", "plain-hour", "no-rules"],
)
def test_no_hour_of_its_own(
    ccnl: str, level: str | None, balance: LeaveBalance
) -> None:
    """Without hours left, the clause or the rules, the monthly pay stands."""
    ctx = run_context(ccnl, level or "C", month=12)
    rules = None if level is None else leave_terms(ctx).rules

    assert bank_hour(ctx, LeaveAccount((balance,)), rules) == {}
