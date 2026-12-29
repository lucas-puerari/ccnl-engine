"""Regression tests for the PdR cap and the trattamento integrativo recovery.

PdR 6,000 EUR with annual cap 5,000 EUR:
    The 1,000 EUR excess must return to the ordinary IRPEF base.
    Source: L. 199/2025 art. 1 co. 9.

Second PdR bonus with partially consumed plafond:
    Only the remaining headroom is eligible; the excess is ordinary.
    Source: L. 199/2025 art. 1 co. 9, cumulative 5,000 EUR cap.

Trattamento integrativo: no over-recovery across a full year.
    Once the recognized credit has been fully recovered,
    credit_recovered_ytd must never exceed credit_recognized_ytd.
    Source: D.L. 3/2020 art. 1 co. 3.

TrattamentoAccount invariant: recovered > recognized raises ValueError
    at construction, preventing the invalid state from being representable.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import BonusEvent
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount
from tests.integration.italian_payroll_engine.period.builders import (
    account_total,
    period_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL_METAL = "metalmeccanico-federmeccanica"
_LEVEL_C3 = "C3"
_CCNL_PORTIERI = "portieri-fabbricati-confedilizia"
_LEVEL_B5 = "B5"
_YEAR = 2026
_ZERO = Decimal(0)

_PRIOR_INCOME = Decimal("25000.00")


def _req_metal(
    month: int,
    opening: PeriodState | None = None,
    events: tuple[object, ...] = (),
    income: Decimal | None = _PRIOR_INCOME,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        prior_year=PriorYearTaxFacts(employment_income=income),
        period_id=PeriodId(year=_YEAR, month=month),
        payment_date=date(_YEAR, month, 28),
        ccnl_id=_CCNL_METAL,
        level_code=_LEVEL_C3,
        opening_state=opening or PeriodState.zero(),
        events=events,  # type: ignore[arg-type]
    )


def _req_portieri(
    month: int,
    opening: PeriodState | None = None,
    events: tuple[object, ...] = (),
    income: Decimal | None = _PRIOR_INCOME,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        prior_year=PriorYearTaxFacts(employment_income=income),
        period_id=PeriodId(year=_YEAR, month=month),
        payment_date=date(_YEAR, month, 28),
        ccnl_id=_CCNL_PORTIERI,
        level_code=_LEVEL_B5,
        opening_state=opening or PeriodState.zero(),
        events=events,  # type: ignore[arg-type]
    )


def _sum_account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum((e.amount for e in result.ledger_entries if e.account == account), _ZERO)


class TestPdRExcessReturnsToIrpef:
    """PdR 6,000 EUR with 5,000 EUR annual cap."""

    def test_substitute_tax_capped_at_5000(self) -> None:
        """SUBSTITUTE_TAX must be 50.00 (5,000 EUR * 1%), not 60.00."""
        bonus = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("6000.00"),
            kind="productivity_bonus",
        )
        result = calculate_period(
            _req_metal(1, events=(bonus,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        sub_tax = _sum_account(result, AccountKind.SUBSTITUTE_TAX)
        assert sub_tax == Decimal("50.00"), (
            f"Expected SUBSTITUTE_TAX=50.00 (5,000 * 1%); got {sub_tax}. "
            "The 1,000 EUR excess must not be taxed at the substitute rate."
        )

    def test_pdr_ytd_capped_at_5000(self) -> None:
        """pdr_ytd must record 5,000 EUR eligible, not 6,000 EUR gross."""
        bonus = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("6000.00"),
            kind="productivity_bonus",
        )
        result = calculate_period(
            _req_metal(1, events=(bonus,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert result.closing_state.cash.fringe.pdr == Decimal("5000.00"), (
            f"pdr_ytd must be 5,000 (cap); got {result.closing_state.cash.fringe.pdr}."
        )

    def test_excess_increases_ordinary_irpef_base(self) -> None:
        """Ordinary IRPEF must be higher for a 6,000 EUR PdR than for 5,000 EUR."""
        bonus_5k = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("5000.00"),
            kind="productivity_bonus",
        )
        bonus_6k = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("6000.00"),
            kind="productivity_bonus",
        )
        result_5k = calculate_period(
            _req_metal(1, events=(bonus_5k,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        result_6k = calculate_period(
            _req_metal(1, events=(bonus_6k,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        irpef_5k = _sum_account(result_5k, AccountKind.ORDINARY_TAX)
        irpef_6k = _sum_account(result_6k, AccountKind.ORDINARY_TAX)
        assert irpef_6k > irpef_5k, (
            f"A 6,000 EUR PdR must produce higher IRPEF than 5,000 EUR "
            f"because the 1,000 EUR excess returns to the ordinary base. "
            f"Got irpef_5k={irpef_5k}, irpef_6k={irpef_6k}."
        )

    def test_reconcile_passes(self) -> None:
        """All reconciliation invariants including I16 must pass."""
        bonus = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("6000.00"),
            kind="productivity_bonus",
        )
        opening = PeriodState.zero()
        result = calculate_period(
            _req_metal(1, opening=opening, events=(bonus,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        rec = reconcile(result, opening)
        assert rec.ok, f"Reconcile violated: {rec.violations}"


class TestSecondPdRPartialPlafond:
    """second PdR with partially consumed plafond."""

    def test_first_pdr_fully_eligible(self) -> None:
        """First 3,000 EUR PdR, 287.45 of INPS: 2,712.55 eligible, 27.13 tax.

        AdE circ. 28/E/2016 par. 1.4: the PdR is taken net of its INPS.  The
        run pays 494.22 on 5,158.26, 9.49% and the additional 1% past the
        threshold: the PdR takes 3,000 / 5,158 of it.
        """
        bonus = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("3000.00"),
            kind="productivity_bonus",
        )
        result = calculate_period(
            _req_metal(1, events=(bonus,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        sub_tax = _sum_account(result, AccountKind.SUBSTITUTE_TAX)
        assert sub_tax == Decimal("27.13")
        assert result.closing_state.cash.fringe.pdr == Decimal("2712.55")

    def test_second_pdr_only_headroom_eligible(self) -> None:
        """Second 3,000 EUR PdR: 2,287.45 of headroom left, sub_tax = 22.87."""
        bonus1 = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("3000.00"),
            kind="productivity_bonus",
        )
        r1 = calculate_period(
            _req_metal(1, events=(bonus1,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        bonus2 = BonusEvent(
            event_date=date(_YEAR, 2, 15),
            amount=Decimal("3000.00"),
            kind="productivity_bonus",
        )
        r2 = calculate_period(
            _req_metal(2, opening=r1.closing_state, events=(bonus2,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        sub_tax = _sum_account(r2, AccountKind.SUBSTITUTE_TAX)
        assert sub_tax == Decimal("22.87"), (
            f"Expected 22.87 (2,287.45 EUR * 1%); got {sub_tax}. "
            "Only 2,287.45 EUR headroom remains after the first period."
        )
        assert r2.closing_state.cash.fringe.pdr == Decimal("5000.00")

    def test_second_pdr_excess_in_ordinary_base(self) -> None:
        """The 1,000 EUR excess in period 2 must raise ordinary IRPEF vs zero-bonus."""
        bonus1 = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("3000.00"),
            kind="productivity_bonus",
        )
        r1 = calculate_period(
            _req_metal(1, events=(bonus1,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        bonus2 = BonusEvent(
            event_date=date(_YEAR, 2, 15),
            amount=Decimal("3000.00"),
            kind="productivity_bonus",
        )
        r2_with_bonus = calculate_period(
            _req_metal(2, opening=r1.closing_state, events=(bonus2,)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        r2_no_bonus = calculate_period(
            _req_metal(2, opening=r1.closing_state),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        irpef_bonus = _sum_account(r2_with_bonus, AccountKind.ORDINARY_TAX)
        irpef_plain = _sum_account(r2_no_bonus, AccountKind.ORDINARY_TAX)
        assert irpef_bonus > irpef_plain, (
            "The 1,000 EUR excess PdR must raise ordinary IRPEF in period 2."
        )


class TestTrattamentoNoOverRecovery:
    """trattamento integrativo — recovered never exceeds recognized."""

    def test_no_over_recovery_across_12_months(self) -> None:
        """After Jan credit + Feb large bonus, recovery never exceeds recognized.

        Source: D.L. 3/2020 art. 1 co. 3 — the claw-back cannot exceed
        the credit originally granted.
        """
        opening = PeriodState.zero()
        for month in range(1, 13):
            events: tuple[object, ...] = ()
            if month == 2:
                events = (
                    BonusEvent(
                        event_date=date(_YEAR, 2, 15),
                        amount=Decimal("25000.00"),
                        kind="bonus",
                    ),
                )
            req = _req_portieri(month, opening=opening, events=events)
            result = calculate_period(
                req, repo=bundled_repository(), resolver=bundled_policies()
            )
            cs = result.closing_state
            assert cs.cash.trattamento.recovered <= cs.cash.trattamento.recognized, (
                f"Month {month}: recovered {cs.cash.trattamento.recovered} > "
                f"recognized {cs.cash.trattamento.recognized}"
            )
            rec = reconcile(result, opening)
            assert rec.ok, f"Month {month} reconcile failed: {rec.violations}"
            opening = result.closing_state

    def test_january_credit_recognized(self) -> None:
        """Portieri B5 January must recognize trattamento integrativo = 92.31."""
        result = calculate_period(
            _req_portieri(1), repo=bundled_repository(), resolver=bundled_policies()
        )
        tratt = result.tax_computation.trattamento_integrativo
        assert tratt == Decimal("92.31"), (
            f"Expected 92.31 trattamento integrativo in January for B5; got {tratt}."
        )


class TestReconciliationInvariant:
    """TrattamentoAccount.recovered must never exceed recognized."""

    def test_over_recovery_raises_at_construction(self) -> None:
        """TrattamentoAccount raises when recovered > recognized."""
        with pytest.raises(ValueError, match="recovered"):
            TrattamentoAccount(
                recognized=Decimal("50.00"),
                recovered=Decimal("100.00"),
            )

    def test_equal_recovered_and_recognized_accepted(self) -> None:
        """TrattamentoAccount accepts recovered == recognized (full recovery)."""
        acc = TrattamentoAccount(
            recognized=Decimal("92.31"),
            recovered=Decimal("92.31"),
        )
        assert acc.recovered == acc.recognized

    def test_zero_recovered_accepted(self) -> None:
        """TrattamentoAccount accepts recovered == 0 (no recovery yet)."""
        acc = TrattamentoAccount(
            recognized=Decimal("92.31"),
            recovered=Decimal("0.00"),
        )
        assert acc.recovered == Decimal("0.00")


class TestPdREligibilityFailClosed:
    """Fail-closed: unknown prior income must not grant the PdR substitute rate."""

    def test_unknown_prior_income_no_substitute_tax(self) -> None:
        """A productivity_bonus with unknown prior income yields SUBSTITUTE_TAX=0.

        Fail-closed: when the worker's prior-year reddito is unknown the engine
        must apply ordinary IRPEF rather than the 1% substitute rate.
        """
        bonus = BonusEvent(
            event_date=date(_YEAR, 1, 15),
            amount=Decimal("1000.00"),
            kind="productivity_bonus",
        )
        result = calculate_period(
            _req_metal(1, events=(bonus,), income=None),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        sub_tax = _sum_account(result, AccountKind.SUBSTITUTE_TAX)
        assert sub_tax == _ZERO, (
            f"productivity_bonus with unknown prior-year income must not receive "
            f"the substitute rate; got SUBSTITUTE_TAX={sub_tax}."
        )


# ---------------------------------------------------------------------------
# BonusEvent posted as PdR bonus → substitute-tax applies
#
# L. 199/2025 art. 1 co. 9: PdR bonuses up to 5,000 EUR are subject to a
# 1% flat substitute tax in place of ordinary IRPEF.  A 1,000 EUR PdR bonus
# must produce SUBSTITUTE_TAX = 10.00 and MUST NOT increase ORDINARY_TAX.
# ---------------------------------------------------------------------------


def test_pdr_bonus_substitute_tax() -> None:
    """A 1,000 EUR PdR bonus must post SUBSTITUTE_TAX = 9.05.

    Source: L. 199/2025 art. 1 co. 9 — tassazione sostitutiva 1% on PdR up
    to 5,000 EUR, on the 905.10 left after 9.49% of employee INPS (AdE circ.
    28/E/2016 par. 1.4).
    """
    bonus = BonusEvent(
        event_date=date(_YEAR, 1, 15),
        amount=Decimal("1000.00"),
        kind="productivity_bonus",
    )
    result = calculate_period(
        replace(
            period_request(events=(bonus,)),
            prior_year=PriorYearTaxFacts(employment_income=Decimal("25000.00")),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    sub_tax = account_total(result, AccountKind.SUBSTITUTE_TAX)
    assert sub_tax == Decimal("9.05"), (
        f"SUBSTITUTE_TAX for a 1,000 EUR PdR bonus must be 9.05 (1% of 905.10); "
        f"got {sub_tax}.  BonusEvent currently has no PdR classification."
    )
