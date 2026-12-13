"""Logistica viaggianti: the work injury by the section of the employer.

Section one, art. 63 B 5 bis: "il trattamento complessivo di cui comma 12
della precedente lettera A)", 100% of the gross retribuzione globale for 3
months and 50% for 5 more (5 and 7 beyond 5 years of service).  Section two,
art. 77 c. 8, for an employer of the legacy section: INAIL topped up to 100%
of the net pay until recovery.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _top_up(month: int, *, legacy: bool | None) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                level_code="C3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            facts=PeriodFacts(
                events=(WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31)),)
            ),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")),
        Decimal(0),
    )


@pytest.mark.parametrize("legacy", [False, None, True])
def test_the_first_three_months_are_topped_up_in_every_section(
    legacy: bool | None,
) -> None:
    """March, days 51-81: 100% gross (section one) or net (section two)."""
    assert _top_up(3, legacy=legacy) > 0


def test_after_three_months_only_section_two_tops_up() -> None:
    """May, days 113-143: section one pays half, below INAIL's 75%; art. 77 all."""
    assert _top_up(5, legacy=False) == 0
    assert _top_up(5, legacy=None) == 0
    assert _top_up(5, legacy=True) > 0
