"""Commercio, operatori di vendita: the TFR clauses of protocol arts. 9 and 20.

2026 text, PDF pp. 496 and 504.  Art. 20: "è facoltà dell'azienda, salvo
espresso patto contrario, dedurre dal trattamento di fine rapporto quanto
l'Operatore di Vendita percepisca, in conseguenza del licenziamento, per
eventuali atti di previdenza (Casse Pensioni, previdenza, assicurazioni
varie) compiuti dall'azienda".  The deduction rests on the employer's
choice and on what a policy pays the worker, facts outside the run: the
employer states the TFR net of it, and the run pays and taxes that payout.
Art. 9 reckons the military service in the TFR base; compulsory service is
suspended since 1 January 2005 (art. 1929 D.Lgs. 66/2010), so no run of
2026-2027 has it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import DecisionOrigin
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import NoPensionFund, TfrFundBalance
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

#: TFR due, 6,000.00, less 1,500.00 an employer policy pays on dismissal.
_NET_OF_THE_POLICY = Decimal("4500.00")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize("level_code", ["OV1", "OV2"])
def test_the_tfr_net_of_the_employer_policy_is_paid(level_code: str) -> None:
    """The stated payout, after the art. 20 deduction, is paid and taxed."""
    result = calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employer=EmployerProfile(headcount=Headcount(50)),
            seniority=new_hire(2020),
            ccnl_id="commercio-confcommercio",
            level_code=level_code,
            employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 31)),
            tfr_fund=TfrFundBalance(2025, Decimal("6000.00"), Decimal(0), Decimal(0)),
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            events=(
                TerminationTFREvent(
                    date(2026, 3, 31),
                    amount=_NET_OF_THE_POLICY,
                    separate_tax_rate=Decimal("0.23"),
                ),
            ),
            run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    (decision,) = (d for d in result.decisions if d.capability == "termination_tfr")
    paid = sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_SETTLEMENT
        ),
        Decimal(0),
    )
    assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
    assert paid == _NET_OF_THE_POLICY
