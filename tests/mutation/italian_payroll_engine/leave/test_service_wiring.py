"""Direct checks of leave notices, bank cashout and permit valuation wiring."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.leave import services
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.run.models import RunLeave
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from tests.mutation.italian_payroll_engine.leave.settlement.test_services import _terms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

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
    """Four separate notices survive the accrual and settlement pipeline."""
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
    monkeypatch.setattr(services, "sick_month_notice", lambda *_: notices[1:2])
    monkeypatch.setattr(services, "CCNLOvertimeBands", SimpleNamespace(of=bands))
    monkeypatch.setattr(services, "accrue_banked", banked)
    monkeypatch.setattr(
        services, "accrue_reduction", lambda *_: (opening, notices[2:3])
    )
    monkeypatch.setattr(services, "hours_notice", lambda *_, **_kw: notices[3:])
    monkeypatch.setattr(services, "_paid", paid)
    change = Mock(return_value=_D(100))

    run = services.run_leave(ctx, _D(20), change)

    bands.assert_called_once_with(_BANK, 2026, level_code="synthetic", roles=roles)
    banked.assert_called_once_with(opening, _RULES, (), rated_bands)
    paid.assert_called_once_with(ctx, opening, terms, _D(20), change)
    assert run.issues == notices


@pytest.mark.parametrize("role", [None, "bank_cashout_long_absence"])
def test_role_cashout_updates_the_account_when_no_ordinary_bank_payout_is_due(
    role: str | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two banked hours at €1,600/160 = €20; other leave stays on account."""
    bank = present(_RULES.banked_overtime)
    assert bank.cashout_role == "bank_cashout_long_absence"
    bank_balance = LeaveBalance(bank.bucket, 2026, _D(24), _D(0))
    ferie = LeaveBalance(LeaveBucket.FERIE, 2026, _D(36), _D(0))
    opening = LeaveAccount().with_balances(bank_balance, ferie)
    terms = LeaveTerms(_RULES, "rule", "version")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            closes_employment=False,
            request=SimpleNamespace(
                roles=None if role is None else frozenset({role}),
                employer=SimpleNamespace(flexibility_programme_month=None),
            ),
        ),
    )
    monkeypatch.setattr(services, "_taken", lambda *_: (opening, None))
    deadline = Mock(return_value=None)
    monkeypatch.setattr(services, "_deadline_payout", deadline)
    monkeypatch.setattr(services, "_bank_payout", lambda *_: None)
    pay = replace(_terms(_RULES, _D(160)), monthly_pay=_D(1600))
    monkeypatch.setattr(services, "_settlement_terms", lambda *_: pay)

    change = Mock()
    result = services._paid(ctx, opening, terms, _D(0), change)

    deadline.assert_called_once_with(ctx, opening, terms, change)
    if role is None:
        assert result.bank is None
        assert result.account == opening
    else:
        assert result.bank is not None
        (item,) = result.bank.items
        assert (item.quantity, item.amount) == (_D(2), _D(20))
        assert result.account == opening.with_balances(
            replace(bank_balance, settled=True)
        )


@pytest.mark.parametrize(("year_end_pay", "amount"), [(False, 50), (True, 55)])
def test_deadline_payout_valuates_old_pay_only_if_the_clause_requires_it(
    year_end_pay: bool, amount: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Five carried hours use €1,600/160 or December's €1,760/160."""
    bucket = LeaveBucket.ROL
    deadline = PermitDeadline(
        carry_until_month=6,
        carry_fixed=True,
        buckets=(bucket,),
        permits_hourly=True,
        year_end_pay=year_end_pay,
    )
    rules = _RULES.model_copy(
        update={
            "permit_deadline": deadline,
            "termination": LeaveTermination(permits_hourly=True),
        }
    )
    pay = replace(_terms(rules, _D(160)), monthly_pay=_D(1600))
    monkeypatch.setattr(services, "_settlement_terms", lambda *_: pay)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                period_id=PeriodId(2026, 6), employer=SimpleNamespace()
            ),
        ),
    )
    change = Mock(return_value=_D(160))
    opening = LeaveAccount((LeaveBalance(bucket, 2025, _D(60), _D(0)),))

    result = services._deadline_payout(ctx, opening, pay.leave, change)

    assert result is not None
    (item,) = result.items
    assert (item.quantity, item.amount) == (_D(5), _D(amount))
    if year_end_pay:
        change.assert_called_once_with(2025)
    else:
        change.assert_not_called()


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
