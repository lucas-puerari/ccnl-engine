"""Logistica viaggianti: the work injury by the section of the employer.

Section one, art. 63 B 5 bis: "il trattamento complessivo di cui comma 12
della precedente lettera A)", 100% of the gross retribuzione globale for 3
months and 50% for 5 more (5 and 7 beyond 5 years of service).  Section two,
art. 77 c. 8, for an employer of the legacy section: INAIL topped up to 100%
of the net pay until recovery.  An unstated section pays section one and
reports the missing fact: neither treatment is the more favourable in every
month (gross in full first, net to recovery after).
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _run(month: int, *, legacy: bool | None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                roles=frozenset(),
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


def _top_up(month: int, *, legacy: bool | None) -> Decimal:
    result = _run(month, legacy=legacy)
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


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_section_one_tops_up_to_the_gross_section_two_to_the_net() -> None:
    """March, INAIL at 60%: the gross of art. 63 tops up more than the net of art. 77.

    Days 51-81; an unstated section pays section one.
    """
    one, unstated, two = (_top_up(3, legacy=v) for v in (False, None, True))

    assert one == unstated
    assert one > two > 0


def test_section_one_tops_up_half_after_three_months() -> None:
    """July, days 174-204, no holiday: half the gross, below INAIL's 75%: none."""
    assert _top_up(7, legacy=False) == 0


@pytest.mark.parametrize(
    ("legacy", "missing"), [(None, True), (False, False), (True, False)]
)
def test_an_unstated_section_is_a_missing_fact(
    legacy: bool | None, missing: bool
) -> None:
    """The run reports the section it could not tell, and only then."""
    facts = {i.fact for i in _run(3, legacy=legacy).issues if i.code == "missing_fact"}
    assert ("legacy_section_applicable" in facts) is missing
