"""Signed base Art. 48 p. 81 and Art. 57 p. 87: stated recoveries and TFR."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    EmploymentPeriod,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    TfrFundBalance,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
_ID = "gomma-plastica-federazione-gomma-plastica"


def _withheld(result: PeriodResult) -> Decimal:
    """Sum the decisions for the employer's documented property claim.

    Returns:
        The amount withheld from the worker's pay.
    """
    return sum(
        (
            d.amount
            for d in result.decisions
            if d.inputs.get("withholding_id") == "property" and d.amount is not None
        ),
        Decimal(0),
    )


def test_unreturned_tools_are_charged_at_settlement() -> None:
    """Art. 48 p. 81: EUR 80 of unreturned tools reduces final cash by EUR 80."""
    loss = PersonalWithholding(
        "property",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(80),
        Decimal(20),
        whole_at_end=True,
    )
    worker = Employment(
        ccnl_id=_ID,
        level_code="I",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(
            date(2025, 1, 1),
            date(2026, 1, 31),
            TerminationCause.RESIGNATION,
        ),
        personal_withholdings=(loss,),
    )
    assert _withheld(regular_period(employment=worker)) == Decimal(80)


def test_negligent_loss_uses_article_29_monthly_cap() -> None:
    """Art. 48 p. 81: EUR 300 negligent loss takes EUR 161.47 this month."""
    claim = PersonalWithholding(
        "property",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(300),
        damage=DamageClaim(DamagedThing.OTHER, gross_fault=False),
    )
    worker = Employment(
        ccnl_id=_ID,
        level_code="I",
        contract_type=Permanent(),
        personal_withholdings=(claim,),
    )
    assert _withheld(regular_period(employment=worker)) == Decimal("161.47")


def test_second_tfr_advance_in_large_firm_respects_seventy_percent() -> None:
    """Art. 57 p. 87: EUR 500 on EUR 1,000 accrued stays below EUR 700."""
    worker = Employment(
        ccnl_id=_ID,
        level_code="I",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2016, 1, 1)),
        tfr_fund=TfrFundBalance(2025, Decimal(1000), advances=Decimal(100)),
    )
    employer: EmployerProfile = replace(EMPLOYER, headcount=Headcount(51))
    result = regular_period(
        employment=worker,
        employer=employer,
        events=(TfrAdvanceEvent(date(2026, 1, 20), Decimal(500)),),
    )
    assert any(
        d.reason_code == "tfr_advance_paid" and d.amount == Decimal(500)
        for d in result.decisions
    )
    assert not any(i.code == "tfr_advance_above_share" for i in result.issues)
    over = regular_period(
        employment=worker,
        employer=employer,
        events=(TfrAdvanceEvent(date(2026, 1, 20), Decimal(800)),),
    )
    assert any(i.code == "tfr_advance_above_share" for i in over.issues)
