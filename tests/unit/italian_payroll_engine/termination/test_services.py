"""What the closing run owes after its amounts, put together.

A Turismo level 4 dismissed on 30 November 2026 after eleven months:

- notice indemnity of 1,000 less 94.90 of INPS, 23%: 208.17;
- NASpI: 649.73 x 11 / 12 = 595.58, the cent cut off.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    TerminationCause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import NoticeIndemnityItem
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.termination.services import termination_charges
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire


def test_the_charges_carry_the_notice_tax_and_the_contribution() -> None:
    """One entry each, and the contribution is the only item added."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=11, year=2026),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 11, 30),
            ended_by=TerminationCause.DISMISSAL,
            just_cause=False,
        ),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    item = NoticeIndemnityItem(
        item_id="notice-1",
        competence_period=CompetencePeriod(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        quantity=Decimal(1),
        amount=Decimal(1000),
    )

    charges = termination_charges(ctx, (item,), Decimal("94.90"), Decimal("0.23"))

    assert [(e.account, e.amount) for e in charges.entries] == [
        (AccountKind.SEPARATE_TAX, Decimal("208.17")),
        (AccountKind.EMPLOYER_CONTRIBUTIONS, Decimal("595.58")),
    ]
    assert [i.amount for i in charges.items] == [Decimal("595.58")]
    assert [(d.capability, d.amount) for d in charges.decisions] == [
        ("termination_notice", Decimal("208.17")),
        ("naspi_dismissal", Decimal("595.58")),
    ]
    assert [(i.fact, i.blocks) for i in charges.issues] == [("naspi_case", True)]
