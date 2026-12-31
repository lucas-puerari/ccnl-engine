"""Fiavet Art. 13 in the 2024 renewal, PDF pp. 10-12; Art. 11 in 2019, p. 9.

Art. 13(10): no agreement by 31 October 2026 after a platform was presented,
November 2027 fallback. Full level 4: EUR 140. With 73 unpaid days in 2026
and EUR 12 of absorbable treatment: 140 x 292/365 - 12 = 100. At half time,
the agreed EUR 140 welfare alternative is EUR 70. Art. 11(4): local result
bonuses are "variabili e non predeterminabili" and count for no other institute.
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
    PeriodInput,
)
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
_HIRED = date(2025, 1, 1)
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _fallback(
    level: str,
    choice: str,
    *,
    half_time: bool = False,
    unpaid: int = 0,
    offset: int = 0,
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            prior_year=PriorYearTaxFacts(
                unpaid_absence_days=unpaid, pay_above_ccnl=Decimal(offset)
            ),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20 if half_time else 40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset({"ebnt", "fondo_est", "quas"}),
                second_level_premium=False,
                second_level_elements=(),
                options={"guarantee_element": choice},
            ),
        )
    )
    return {
        e.entry_id.removesuffix("_2027-11-regular_evt0"): e.amount
        for e in result.ledger_entries
        if e.entry_id.endswith("_evt0")
    }


@pytest.mark.parametrize(
    ("level", "due"),
    [("QA", 186), ("2", 158), ("4", 140), ("6S", 112)],
    ids=["qa", "level-2", "level-4", "level-6s"],
)
def test_november_2027_fallback_pays_the_printed_band(level: str, due: int) -> None:
    """One full eligible year, no absorption: pay the November table in cash."""
    assert _fallback(level, "cash") == {"cash": Decimal(due)}


def test_fallback_is_adjusted_for_service_and_absorption() -> None:
    """EUR 140 x 292 / 365 less EUR 12 of eligible absorption = EUR 100."""
    assert _fallback("4", "cash", unpaid=73, offset=12) == {"cash": Decimal(100)}


def test_agreed_welfare_replaces_cash_and_is_prorated() -> None:
    """EUR 140 x 20 / 40 = EUR 70 in kind; no platform or exemption owes zero."""
    assert _fallback("2", "welfare", half_time=True) == {"ncb": Decimal(70)}
    assert _fallback("4", "not_due") == {}


def test_local_result_bonus_does_not_accrue_other_entitlements() -> None:
    """A stated EUR 500 bonus adds EUR 500 cash gross, no EUR 37.04 TFR accrual."""
    plain = run("regular", 3, ccnl=_AGREEMENT)
    event = BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    paid = run("regular", 3, ccnl=_AGREEMENT, events=(event,))
    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert amount(paid, "tfr_2026-03-regular") - amount(
        plain, "tfr_2026-03-regular"
    ) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months
