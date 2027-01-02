"""Direct checks of leave notices, bank cashout and permit valuation wiring."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave import services
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.run.models import RunLeave
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.period.builders import period_request

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_AD_PERSONAM = IndividualElement("ad_personam", Decimal(100), tfr_relevant=False)
_TEXTILE = "tessile-moda-artigianato-confartigianato"
_D = Decimal
_BANK = load_ccnl("bancari-abi")
_RULES = present(present(_BANK.work_rules).leave_rules)


def _notice(code: str) -> CalculationIssue:
    return CalculationIssue(
        code,
        "Check leave information.",
        CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
    )


def test_regular_leave_keeps_all_notices_and_accrual_inputs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Five separate notices survive the accrual and settlement pipeline."""
    roles = frozenset({"bank_cashout_long_absence"})
    opening = LeaveAccount()
    terms = LeaveTerms(_RULES, "rule", "version")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            opening=SimpleNamespace(accrual=SimpleNamespace(leave=opening)),
            run_kind=RunKind.REGULAR,
            contract=SimpleNamespace(ccnl=_BANK),
            cp=SimpleNamespace(year=2026),
            request=SimpleNamespace(
                level_code="synthetic",
                roles=roles,
                events=(),
                employer=SimpleNamespace(flexibility_programme_month=None),
            ),
        ),
    )
    notices = tuple(
        _notice(code)
        for code in (
            "seniority_unknown",
            "leave_qualifying_rotation_assumed",
            "sickness_unknown",
            "election_unknown",
            "hours_unknown",
        )
    )
    facts = object()
    rated_bands = object()
    bands = Mock(return_value=rated_bands)
    banked = Mock(return_value=opening)
    paid = Mock(return_value=RunLeave(opening))
    monkeypatch.setattr(services, "leave_terms", lambda _: terms)
    monkeypatch.setattr(services, "accrual_facts", lambda *_: facts)
    monkeypatch.setattr(services, "accrue_month", lambda *_: opening)
    monkeypatch.setattr(services, "operaio_service_notice", lambda *_: notices[:1])
    monkeypatch.setattr(services, "rotation_notice", lambda *_: notices[1:2])
    monkeypatch.setattr(services, "sick_month_notice", lambda *_: notices[2:3])
    monkeypatch.setattr(services, "CCNLOvertimeBands", SimpleNamespace(of=bands))
    monkeypatch.setattr(services, "accrue_banked", banked)
    monkeypatch.setattr(
        services, "accrue_reduction", lambda *_: (opening, notices[3:4])
    )
    monkeypatch.setattr(services, "hours_notice", lambda *_, **_kw: notices[4:])
    monkeypatch.setattr(services, "_paid", paid)
    change = Mock(return_value=_D(100))

    run = services.run_leave(ctx, _D(20), change)

    bands.assert_called_once_with(_BANK, 2026, level_code="synthetic", roles=roles)
    banked.assert_called_once_with(opening, _RULES, (), rated_bands)
    paid.assert_called_once_with(ctx, opening, terms, _D(20), change)
    assert run.issues == notices


@pytest.mark.parametrize(
    ("eligible", "twelfths", "known", "amount"),
    [
        (False, 24, True, None),
        (True, 0, True, None),
        (True, 1, True, "1.39"),
        (True, 24, True, "33.46"),
        (True, 24, False, None),
    ],
    ids=["no-role", "fully-rested", "one-twelfth", "two-hours", "unknown-history"],
)
def test_role_cashout_updates_the_account_when_no_ordinary_bank_payout_is_due(
    *, eligible: bool, twelfths: int, known: bool, amount: str | None
) -> None:
    """ABI pays positive hours at €2,742.34 / 204.92 plus their 25% premium."""
    request = replace(
        period_request(month=3, ccnl="bancari-abi", level="3A1"),
        roles=frozenset({"bank_cashout_long_absence"}) if eligible else frozenset(),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    bank_balance = LeaveBalance(
        LeaveBucket.BANCA_ORE,
        2026,
        _D(24),
        _D(24 - twelfths),
        premium_twelfths=_D(twelfths) / 4,
    )
    ferie = LeaveBalance(LeaveBucket.FERIE, 2026, _D(36), _D(0))
    opening = LeaveAccount(known=known).with_balances(bank_balance, ferie)
    terms = services.leave_terms(ctx)

    result = services._paid(ctx, opening, terms, _D(0), lambda _: _D(0))

    if not eligible or not twelfths:
        assert result.bank is None
        assert result.account == opening
    elif not known:
        settlement = present(result.bank)
        assert settlement.items == ()
        assert settlement.decision.reason_code == "leave_history_unknown"
        assert result.account == opening
    else:
        (item,) = present(result.bank).items
        assert (item.quantity, item.amount) == (_D(twelfths) / 12, _D(present(amount)))
        assert result.account == opening.with_balances(
            replace(bank_balance, settled=True)
        )


@pytest.mark.parametrize(
    ("carry_years", "year_end_pay", "known", "amount"),
    [
        (1, False, True, "57.94"),
        (1, True, True, "62.94"),
        (0, True, True, "57.94"),
        (1, True, False, None),
    ],
    ids=["current-rate", "prior-december-rate", "same-year", "unknown-history"],
)
def test_deadline_payout_valuates_old_pay_only_if_the_clause_requires_it(
    carry_years: int, *, year_end_pay: bool, known: bool, amount: str | None
) -> None:
    """Five hours use €1,946.84 / 168, plus €1/h only for prior-year pay."""
    request = period_request(month=6, ccnl="logistica-trasporto-confetra", level="3")
    ctx = build_context(request, bundled_repository(), bundled_policies())
    terms = services.leave_terms(ctx)
    bucket = LeaveBucket.ROL
    deadline = PermitDeadline(
        carry_until_month=4,
        carry_fixed=True,
        buckets=(LeaveBucket.EX_FESTIVITA,),
        apart=PermitDeadline(
            carry_until_month=6,
            carry_years=carry_years,
            carry_fixed=True,
            buckets=(bucket,),
            permits_hourly=True,
            year_end_pay=year_end_pay,
        ),
    )
    rules = present(terms.rules).model_copy(
        update={"permit_deadline": deadline, "termination": None}
    )
    year = 2026 - carry_years
    due = LeaveBalance(bucket, year, _D(60), _D(0))
    opening = LeaveAccount(known=known).with_balances(
        due,
        LeaveBalance(bucket, year - 1, _D(12), _D(0)),
        LeaveBalance(LeaveBucket.EX_FESTIVITA, year, _D(24), _D(0)),
    )

    result = services._paid(
        ctx,
        opening,
        replace(terms, rules=rules),
        _D(0),
        lambda accrual_year: _D(168) if accrual_year == 2025 else _D(336),
    )

    settlement = present(result.settlement)
    assert (
        settlement.decision.rule
        == f"{terms.ruleset}:work_rules.leave_rules.permit_deadline"
    )
    if amount is None:
        assert settlement.items == ()
        assert settlement.decision.reason_code == "leave_history_unknown"
        assert result.account == opening
    else:
        (item,) = settlement.items
        assert (item.quantity, item.amount) == (_D(5), _D(amount))
        assert result.account == opening.with_balances(replace(due, settled=True))
    assert settlement.account == result.account


@pytest.mark.parametrize(
    ("element", "whole", "amount", "tfr"),
    [
        ((), True, "50.29", "50.29"),
        ((), False, "46.42", "46.42"),
        # 1,706.03 x 13 / 12 = 1,848.20; less 100.00 x 13 / 12 = 108.33 of it.
        ((_AD_PERSONAM,), True, "53.42", "50.29"),
    ],
)
def test_a_deadline_may_hold_the_extra_months(
    element: tuple[IndividualElement, ...], *, whole: bool, amount: str, tfr: str
) -> None:
    """Five hours of 1,606.03 over 173, and of 1,739.87 with the thirteenth."""
    request = replace(
        period_request(month=12, ccnl=_TEXTILE, level="3"),
        individual_elements=element,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    terms = services.leave_terms(ctx)
    clause = PermitDeadline(
        carry_until_month=12,
        carry_fixed=True,
        buckets=(LeaveBucket.ROL,),
        permits_hourly=True,
        extra_months=whole,
    )
    rules = present(terms.rules).model_copy(update={"permit_deadline": clause})
    due = LeaveBalance(LeaveBucket.ROL, 2025, _D(60), _D(0))

    result = services._paid(
        ctx,
        LeaveAccount(known=True).with_balances(due),
        replace(terms, rules=rules),
        _D(0),
        lambda _: _D(0),
    )

    settlement = present(result.settlement)
    (item,) = settlement.items
    assert (item.amount, settlement.tfr_base) == (_D(amount), _D(tfr))


@pytest.mark.parametrize(
    ("month", "pending"),
    [(5, False), (6, True), (12, True)],
    ids=["ordinary-month", "carry-deadline", "year-end"],
)
def test_unknown_carryover_is_provisional_only_at_a_possible_deadline(
    month: int, *, pending: bool
) -> None:
    """Without an employer choice the possible deadline pays nothing."""
    request = period_request(month=month, ccnl="commercio-confcommercio", level="4")
    ctx = build_context(request, bundled_repository(), bundled_policies())
    terms = services.leave_terms(ctx)
    deadline = present(present(terms.rules).permit_deadline)
    opening = LeaveAccount((LeaveBalance(LeaveBucket.ROL, 2025, _D(24), _D(0)),))

    result = services._deadline_payout(ctx, opening, terms, lambda _: _D(0))

    if not pending:
        assert result is None
    else:
        assert result is not None
        assert result.account == opening
        assert result.items == ()
        assert result.decision.status is CalculationStatus.PROVISIONAL
        assert result.decision.reason_code == "permit_carryover_unknown"
        assert result.decision.source == present(deadline.provenance).location
        assert [issue.code for issue in result.issues] == ["permit_carryover_unknown"]


def test_deadline_values_a_day_permit_at_its_accrual_hours() -> None:
    """A full-time day carried into half time still pays €1,946.84 / 22."""
    request = replace(
        period_request(
            month=11, ccnl="logistica-trasporto-confetra", level="3", weekly_hours=20
        ),
        full_time_weekly_hours=WeeklyHours(_D(40)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    terms = services.leave_terms(ctx)
    bucket = LeaveBucket.GIORNATE_PERMESSO
    rules = LeaveRules(
        default_annual_days=_D(22),
        permits=(PermitRules(bucket=bucket, annual_hours=(PermitHours(hours=_D(4)),)),),
        termination=LeaveTermination(ferie_divisor=_D(22), permits_hourly=False),
        period_hours=terms.period_hours,
        permit_deadline=PermitDeadline(
            carry_until_month=11, carry_fixed=True, buckets=(bucket,)
        ),
    )
    opening = LeaveAccount((
        LeaveBalance(bucket, 2025, _D(12), _D(0), hours_lots=((_D(12), _D(1)),)),
    ))

    result = services._deadline_payout(
        ctx, opening, replace(terms, rules=rules), lambda _: _D(0)
    )

    (item,) = present(result).items
    assert (item.quantity, item.amount) == (_D(1), _D("88.49"))


def test_leave_rules_apply_the_divisor_of_the_held_role() -> None:
    """The role divisor 22 replaces 26, so €2,200 yields €100 per day."""
    basis = LeaveTermination(
        ferie_divisor=_D(26),
        permits_hourly=True,
        ferie_divisor_by_role={"shift": _D(22)},
    )
    rules = _RULES.model_copy(update={"termination": basis})
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(roles=frozenset({"shift"})),
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(work_rules=SimpleNamespace(leave_rules=rules))
            ),
        ),
    )
    assert present(present(services.leave_rules(ctx)).termination).ferie_divisor == _D(
        22
    )
