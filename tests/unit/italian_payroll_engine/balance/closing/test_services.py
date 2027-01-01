"""Advance the posted outcome into the separate cash and competence states."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import TaxYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.closing.services import RunOutcome, closing_state
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    ULTERIORE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.errors import DataIntegrityError, InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.irpef.prior.rules import PriorTotals
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.surtax.conguaglio.rules import ConguaglioSurtax
from italian_payroll_engine.surtax.rules import RunSurtax
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome

_ZERO = Decimal(0)


@pytest.fixture
def outcome() -> RunOutcome:
    """Post an unpaid January with no new earnings or credits.

    Returns:
        The posted outcome before it advances the state.
    """
    return RunOutcome(
        tax_year=2026,
        conguaglio=False,
        payment=PaymentId(PayrollRun.regular(2026, 1).identifier, date(2026, 1, 27)),
        entries=(),
        period_inps_base=_ZERO,
        amounts=_PeriodAmounts(
            monthly_gross=_ZERO,
            inps_employee=_ZERO,
            inps_employer=_ZERO,
            tfr=TfrAccrual(quota=_ZERO),
            period_irpef=_ZERO,
            period_tratt=_ZERO,
            period_surtax=_ZERO,
            period_taxable=_ZERO,
            period_substitute_tax=_ZERO,
            pdr_eligible=_ZERO,
        ),
        events=_EventTotals(_ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO),
        somma_esente=SommaEsenteOutcome(),
        recovery_plan=None,
        carried=(),
    )


def test_conguaglio_combines_prior_tax_and_subtracts_the_acconto_refund(
    outcome: RunOutcome,
) -> None:
    """CU totals include previous payers and subtract only the refund actually paid."""
    prior = PriorTotals(
        irpef_withheld=Decimal(230),
        regional_surtax=Decimal(14),
        municipal_advance=Decimal(8),
        municipal_surtax=Decimal(3),
        trattamento_paid=Decimal(100),
    )
    refund = ConguaglioSurtax(refund=Decimal(2), advance_refunded=Decimal(2))
    settlement = replace(
        outcome,
        conguaglio=True,
        amounts=replace(
            outcome.amounts,
            prior=prior,
            period_irpef=Decimal(-30),
            surtax=RunSurtax(refund=refund.refund, conguaglio=refund),
        ),
    )
    closed = closing_state(PeriodState.zero(), settlement)
    assert closed.cash.tax == TaxYtd(
        irpef=Decimal(230 - 30),
        surtax=Decimal(14 + 8 + 3 - 2),
        municipal_advance=Decimal(8 - 2),
        regional_settled=Decimal(14),
        municipal_settled=Decimal(3),
    )
    assert closed.cash.trattamento.recognized == 100
    assert closed.cash.conguaglio == settlement.payment


def test_uncovered_run_is_removed_but_the_untouched_recovery_stays(
    outcome: RunOutcome,
) -> None:
    """Paying a missing January closes its gap, not a future gap or a credit plan."""
    later = PayrollRun.regular(2026, 2).identifier
    plan = RecoveryPlan(ULTERIORE_RECOVERY, Decimal(100), Decimal(10), 10, 0)
    obligation = RecoveryObligation(2026, plan)
    opening = PeriodState(
        cash=TaxCashState(
            tax_year=2026, obligations=EmploymentObligations(recoveries=(obligation,))
        ),
        uncomputed_runs=(outcome.payment.run_id,),
    )
    closed = closing_state(
        opening, replace(outcome, uncomputed=(later,), history_known=False)
    )
    assert closed.uncomputed_runs == (later,)
    assert closed.cash.obligations.recoveries == (obligation,)
    assert closed.cash.payments == (outcome.payment,)
    assert closed.accrual.competence_runs == (outcome.payment.run_id,)
    assert not closed.history_known


@pytest.mark.parametrize(
    ("duplicate", "field", "words"),
    [
        (True, "EmploymentAccrualState.competence_runs", "a run closes once"),
        (False, "EarningsYtd.taxable", "must be a non-negative amount; got -1"),
    ],
)
def test_inconsistent_outcome_reports_engine_fault(
    outcome: RunOutcome, *, duplicate: bool, field: str, words: str
) -> None:
    """Wrap an invalid outcome with its original invariant error as the cause."""
    opening = PeriodState.zero()
    if duplicate:
        opening = closing_state(opening, outcome)
    else:
        outcome = replace(
            outcome, amounts=replace(outcome.amounts, period_taxable=Decimal(-1))
        )
    with pytest.raises(DataIntegrityError, match="Closing state rejected:") as error:
        closing_state(opening, outcome)
    cause = error.value.__cause__
    assert words in str(error.value)
    assert words in str(cause)
    if duplicate:
        assert isinstance(cause, InvalidInputError)
        assert cause.field == field
    else:
        assert isinstance(cause, ValueError)
        assert str(cause).startswith(field)
