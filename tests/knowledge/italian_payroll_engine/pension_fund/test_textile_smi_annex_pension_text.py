"""Previmoda in the signed 2022 CCNL, PDF pp. 200-201, 219-221.

Allegato A, point 5(b), gives a home worker 7.4% of the tariff pay in
place of TFR. Point 9 sends all of it to Previmoda for a worker first
insured after 28 April 1993: on EUR 1,000 of tariff pay, EUR 74, less
EUR 6.23 statutory IVS deduction on EUR 1,245, is EUR 67.77.
Allegato L point 4 keeps the TFR on lost pay in a solidarity contract:
EUR 1,350 lost TFR pay / 13.5 = EUR 100, entirely to the fund, even when
no ERN contribution is payable (point 3). Point 1 keeps the contribution
in the first five months of compulsory maternity despite low INPS base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts, PeriodResult
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    PensionFundEnrolment,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")

_FUND = PensionFundEnrolment(
    "PREVIMODA", Decimal("0.015"), tfr_to_fund=True, enrolled_on=date(2020, 1, 1)
)


def _item(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [item.amount for item in result.pay_items if item.item_id.startswith(prefix)]


def _fund_tfr(result: PeriodResult) -> list[Decimal]:
    return [
        entry.amount
        for entry in result.ledger_entries
        if entry.account is AccountKind.PENSION_FUND_TFR
    ]


def test_post_1993_home_worker_confers_the_whole_tfr_substitute() -> None:
    """Point 9, p. 201: all of the point 5(b) substitute is conferred."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        roles=frozenset({"lavorante_a_domicilio"}),
        pension_fund=_FUND,
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000))),
    )
    assert _item(result, "tfr_") == [Decimal("67.77")]
    assert _fund_tfr(result) == [Decimal("67.77")]


def test_solidarity_lost_pay_goes_to_fund_without_ern_contributions() -> None:
    """Allegato L, pp. 220-221: transfer even when the month pays no ERN."""
    absence = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=False,
    )
    result = commercio_run(
        absence,
        ccnl_id="tessile-smi",
        level_code="4",
        pension_fund=_FUND,
        facts=PeriodFacts(solidarity_lost_tfr_pay=Decimal(1350)),
    )
    assert _item(result, "tfr_") == [Decimal("100.00")]
    assert _fund_tfr(result) == [Decimal("100.00")]
    assert _item(result, "pension_fund_employee") == [Decimal("0.00")]


def test_contributions_continue_in_the_first_five_months_of_maternity() -> None:
    """Allegato L point 1, p. 220: five months remain contributory."""
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))
    result = commercio_run(
        leave,
        ccnl_id="tessile-smi",
        level_code="4",
        pension_fund=_FUND,
    )
    # Level 4 ERN EUR 1,938.95, 1.5% = 29.08, employer 2.24% = 43.43.
    assert _item(result, "pension_fund_employee") == [Decimal("29.08")]
    assert _item(result, "pension_fund_employer") == [Decimal("43.43")]
