"""Pay bases for leave valued by accrual hours."""

from __future__ import annotations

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
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.valuation.services import (
    _exit_hours_shares,
    _proportional_chain,
    _settlement_terms,
    _vertical_ferie_pay,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_FIRST = date(2026, 7, 1)
_CHANGE = date(2026, 7, 16)
_FERIE = LeaveBucket.FERIE
_FULL = MonthlyPayChain(_D(2000), _D(0), ())
_MODULE = "italian_payroll_engine.leave.settlement.valuation.services."


def test_exit_pay_floor_does_not_count_an_hours_change_twice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Known days get twice closing pay; unknown ones keep 1.5 times closing."""
    monkeypatch.setattr(
        "italian_payroll_engine.leave.settlement.valuation.services.run_pay_share",
        lambda _: _D(0),
    )
    half = _FULL.scaled_for_part_time(_D("0.5"))
    whole_week, half_week = WeeklyHours(_D(40)), WeeklyHours(_D(20))
    segments = (
        MonthSegment(_FIRST, "4", whole_week),
        MonthSegment(_CHANGE, "4", half_week),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            month_chains=MonthChains(
                _FULL.scaled_for_part_time(_D("0.75")),
                _FULL,
                ((_FIRST, _FULL), (_CHANGE, half)),
                (_FULL, _FULL),
            ),
            request=SimpleNamespace(
                weekly_hours=half_week,
                full_time_weekly_hours=whole_week,
                month_segments=segments,
            ),
            cp=SimpleNamespace(year=2026),
            contract=SimpleNamespace(tctx=SimpleNamespace(payment=_CHANGE)),
        ),
    )
    balance = LeaveBalance(_FERIE, 2026, _D(240), _D(0), hours_lots=((_D(120), _D(1)),))
    assert _exit_hours_shares(
        ctx, LeaveTerms(None, "test", "1"), LeaveAccount((balance,)), _D(1000)
    ) == {_FERIE: _D("1.75")}


@pytest.mark.parametrize("stretches", [False, True])
def test_only_proportional_allowances_enter_the_supplement(*, stretches: bool) -> None:
    """Select the closing full-time chain and leave out flat allowances."""
    monthly = TimeSeries(
        periods=(ValidityPeriod(valid_from=_FIRST, valid_until=None, value=_D(1)),)
    )
    flat = Allowance(
        code="flat", description="Flat", monthly=monthly, part_time_proportionable=False
    )
    scaled = Allowance(code="scaled", description="Scaled", monthly=monthly)
    allowances = ((flat, _D(500)), (scaled, _D(50)))
    closing = MonthlyPayChain(_D(2000), _D(20), allowances)
    chain = (
        MonthChains(_FULL, _FULL, full_stretches=(_FULL, _FULL, closing))
        if stretches
        else MonthChains(closing, closing)
    )
    ctx = cast("RunContext", SimpleNamespace(month_chains=chain))
    assert _proportional_chain(ctx) == MonthlyPayChain(
        _D(2000), _D(20), ((scaled, _D(50)),)
    )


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
    terms = cast("LeaveTerms", SimpleNamespace(period_hours="hours"))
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


@pytest.mark.parametrize("stated", [False, True])
def test_the_terms_keep_the_facts_of_the_run(
    monkeypatch: pytest.MonkeyPatch, *, stated: bool
) -> None:
    """Closing pay 1000 with 10 outside the TFR and 3 of shifts; 2020 full time."""
    banked: list[tuple[object, ...]] = []

    def premiums(*args: object) -> dict[LeaveBucket, Decimal]:
        banked.append(args)
        return {}

    monkeypatch.setattr(_MODULE + "outside_tfr", lambda chain: chain.base / 100)
    monkeypatch.setattr(_MODULE + "shift_average_outside_tfr", lambda *_: _D(3))
    monkeypatch.setattr(_MODULE + "flexibility_premiums", lambda *_: {})
    monkeypatch.setattr(_MODULE + "bank_premiums", premiums)
    monkeypatch.setattr(_MODULE + "ferie_day_extra", lambda _: _D(0))
    monkeypatch.setattr(_MODULE + "run_pay_share", lambda _: _D(0))
    monkeypatch.setattr(_MODULE + "part_time_ratio", lambda _: _D("0.5"))
    divisor = SimpleNamespace(value=_D(173)) if stated else None
    clause = (
        SimpleNamespace(banked_overtime="banked clause", vertical_week_prorated=False)
        if stated
        else None
    )
    period = SimpleNamespace(recover_excess_ferie=True, leave_cashout_eligible=False)
    ctx = SimpleNamespace(
        month_chains=MonthChains(
            MonthlyPayChain(_D(1000), _D(0), ()), MonthlyPayChain(_D(2000), _D(20), ())
        ),
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(
                parameters=SimpleNamespace(
                    hourly_divisor=SimpleNamespace(period_at=lambda _: divisor)
                )
            ),
            tctx=SimpleNamespace(competence=_FIRST, payment=_CHANGE),
        ),
        request=SimpleNamespace(
            employment_period=period if stated else None, hourly_pay_elements=None
        ),
        cp="period",
        run_id="run",
        resolver=None,
        policy_context=None,
    )
    leave = SimpleNamespace(rules=clause)
    terms = _settlement_terms(cast("RunContext", ctx), cast("LeaveTerms", leave))
    assert terms.hourly_divisor == (_D(173) if stated else None)
    assert terms.leave_cashout_eligible is (False if stated else None)
    assert terms.recover_excess is (True if stated else None)
    assert terms.outside_tfr == _D(13)
    assert terms.full_time_hours_pay == _D(2020)
    assert terms.full_time_hours_outside_tfr == _D(20)
    assert banked == [(LeaveAccount(), "banked clause" if stated else None)]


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
@pytest.mark.parametrize("stretches", [(), ("first", "last")])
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
    monkeypatch.setattr(_MODULE + "part_time_ratio", lambda _: hours)
    monkeypatch.setattr(_MODULE + "_monthly_pay", lambda _, chain: read[chain])
    assert _vertical_ferie_pay(cast("RunContext", ctx), rules) == expected
