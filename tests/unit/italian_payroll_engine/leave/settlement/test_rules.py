"""Which buckets of residual leave are valued by the hour, and with what."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.leave.settlement.models import SettlementTerms
from italian_payroll_engine.leave.settlement.rules import faults_of, quota_of
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from italian_payroll_engine.working_time.types import OvertimeKind

#: A permit bucket the banked hours accrue to.
_BANK = LeaveBucket.ROL
#: A basis that values no hour of permit.
_DAYS_ONLY = LeaveTermination(ferie_divisor=Decimal(26), permits_hourly=False)


def _rules(
    bank: OvertimeBank | None = None, basis: LeaveTermination = _DAYS_ONLY
) -> LeaveRules:
    return LeaveRules(
        default_annual_days=Decimal(26),
        termination=basis,
        permits=(
            PermitRules(bucket=_BANK, annual_hours=(PermitHours(hours=Decimal(32)),)),
        ),
        banked_overtime=bank,
    )


def _terms(rules: LeaveRules) -> SettlementTerms:
    return SettlementTerms(
        leave=LeaveTerms(rules, "ccnl/x", "1"),
        monthly_pay=Decimal(1730),
        hourly_divisor=Decimal(173),
        part_time_ratio=None,
        competence_period=CompetencePeriod(year=2026, month=10),
        payment_date=date(2026, 10, 27),
        tag="2026-10-regular",
        resolver=load_policy_resolver(),
        context=PolicyContext(year=2026, as_of=date(2026, 10, 1)),
        ferie_day_extra=Decimal(2),
    )


@pytest.mark.parametrize(
    "bank",
    [
        OvertimeBank(
            bucket=_BANK, kind_premiums={OvertimeKind.WEEKDAY: Decimal("0.25")}
        ),
        OvertimeBank(bucket=_BANK, cashout_overtime=True),
    ],
)
def test_a_bank_that_prices_its_hours_values_them_by_the_hour(
    bank: OvertimeBank,
) -> None:
    """Either premiums by kind or the overtime cashout price the hours."""
    rules = _rules(bank)
    assert faults_of(rules, {_BANK: Decimal(24)}, _terms(rules)) == {}


def test_a_bank_without_a_price_keeps_the_termination_basis() -> None:
    """No clause values its hours."""
    rules = _rules(OvertimeBank(bucket=_BANK))
    assert faults_of(rules, {_BANK: Decimal(24)}, _terms(rules)) == {
        _BANK: "permit_basis_not_sourced"
    }


def test_the_working_time_reduction_is_valued_by_the_hour() -> None:
    """Its cashout is hourly whatever the basis of the permits."""
    clause = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    cashed = _DAYS_ONLY.model_copy(update={"reduction_cashout": clause})
    rules = _rules(basis=cashed)
    bucket = LeaveBucket.WORKING_TIME_REDUCTION
    assert faults_of(rules, {bucket: Decimal(24)}, _terms(rules)) == {}


def test_the_ferie_extra_is_not_added_to_the_days_of_permit() -> None:
    """EUR 1730 over 26 days, the EUR 2 a day of ferie left out."""
    rules = _rules()
    terms = _terms(rules)
    assert quota_of(LeaveBucket.GIORNATE_PERMESSO, rules, terms) == (
        Decimal(26),
        Decimal(1730),
    )
    assert quota_of(LeaveBucket.FERIE, rules, terms) == (
        Decimal(26),
        Decimal(1730 + 2 * 26),
    )


@pytest.mark.parametrize(("residual", "expected"), [(True, 2630), (False, 1782)])
def test_vertical_ferie_full_time_basis_only_prices_residual_days(
    residual: bool, expected: int
) -> None:
    """A residual day uses the full-time rate plus its daily extra."""
    rules = _rules()
    terms = replace(_terms(rules), vertical_ferie_pay=Decimal(2578))
    assert quota_of(LeaveBucket.FERIE, rules, terms, residual=residual) == (
        Decimal(26),
        Decimal(expected),
    )


def test_a_permit_in_days_with_its_own_divisor() -> None:
    """Servizi ambientali: ferie by 22 on five days a week, permits by 26."""
    basis = LeaveTermination(
        ferie_divisor=Decimal(22), permit_day_divisor=Decimal(26), permits_hourly=True
    )
    rules = _rules(basis=basis)
    terms = _terms(rules)
    assert quota_of(LeaveBucket.GIORNATE_PERMESSO, rules, terms) == (
        Decimal(26),
        Decimal(1730),
    )
    assert quota_of(LeaveBucket.FERIE, rules, terms) == (
        Decimal(22),
        Decimal(1730 + 2 * 22),
    )
    assert quota_of(_BANK, rules, terms) == (Decimal(173), Decimal(1730))


def test_a_bank_with_its_own_hour_needs_no_termination_basis() -> None:
    """EUR 1800 over 150, not 1730 over 173; the ferie stay without a basis."""
    hour = HourlyBase(
        Decimal(12),
        Decimal(1800),
        Decimal(150),
        HourlyBaseMethod.MINIMO_TABELLARE,
        (),
    )
    rules = _rules(OvertimeBank(bucket=_BANK)).model_copy(update={"termination": None})
    terms = replace(_terms(rules), hour_bases={_BANK: hour})
    left = {
        LeaveBucket.FERIE: Decimal(24),
        _BANK: Decimal(120),
        LeaveBucket.EX_FESTIVITA: Decimal(0),
    }

    assert faults_of(rules, left, terms) == {
        LeaveBucket.FERIE: "termination_basis_not_sourced"
    }
    assert quota_of(_BANK, rules, terms) == (Decimal(150), Decimal(1800))

    balances = tuple(
        LeaveBalance(bucket, 2026, twelfths, Decimal(0))
        for bucket, twelfths in left.items()
    )
    settled = settle_leave(
        LeaveAccount(balances), replace(terms, premiums={_BANK: Decimal("0.15")})
    )
    assert [i.amount for i in settled.items] == [Decimal("138.00")]
    assert [b.bucket for b in settled.account.unsettled()] == [LeaveBucket.FERIE]
