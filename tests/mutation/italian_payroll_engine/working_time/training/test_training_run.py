"""The training hours outside the shift, end to end.

Turismo apprendistato 17 aprile 2012 art. 6 c. 3: a level 4 apprentice in
the first year (1,660.69 x 0.80 = 1,328.55) trains 6 hours outside the
shift in March 2026: 1,328.55 / 172 x 6 = 46.3448, EUR 46.34, an ordinary
earning in the INPS, IRPEF and TFR bases; a permanent worker has none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.working_time.training.handlers import TRAINING_PAID

_HIRED = date(2026, 2, 1)


def _run(contract: Apprentice | Permanent, *, train: bool = True) -> PeriodResult:
    events = (TrainingHoursEvent(date(2026, 3, 10), Decimal(6)),) if train else ()
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


def test_the_hours_are_paid_and_enter_every_base() -> None:
    """46.34 more gross, in the INPS base (to the euro) and in the TFR."""
    trained, plain = (
        _run(Apprentice(months_elapsed=1)),
        _run(Apprentice(months_elapsed=1), train=False),
    )
    item = next(i for i in trained.pay_items if i.item_id.endswith("_training"))
    assert item.kind == "one_off_earning"
    assert item.amount == Decimal("46.34")
    assert item.quantity == Decimal(6)
    assert item.item_id == "2026-03-regular_evt0_training"
    assert "6 h at 7.72" in item.source
    assert trained.period_gross - plain.period_gross == Decimal("46.34")
    base = (
        trained.contribution_breakdown.components[0].base
        - plain.contribution_breakdown.components[0].base
    )
    assert base == Decimal(46)  # 1,374.89 -> 1,375 against 1,328.55 -> 1,329
    assert _tfr(trained) - _tfr(plain) == Decimal("3.43")  # 46.34 / 13.5
    decision = next(d for d in trained.decisions if d.capability == "paid_training")
    assert decision.reason_code == TRAINING_PAID
    assert decision.amount == Decimal("46.34")
    assert decision.inputs["hours"] == Decimal(6)
    rate = decision.inputs["hourly_base"]
    assert isinstance(rate, Decimal)
    assert round(rate, 6) == Decimal("7.724128")


def test_a_permanent_worker_is_refused() -> None:
    """The clause pays the apprentices' training."""
    with pytest.raises(InvalidInputError, match="of apprentices"):
        _run(Permanent())
