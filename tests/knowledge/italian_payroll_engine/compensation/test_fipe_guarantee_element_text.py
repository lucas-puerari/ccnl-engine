"""The elemento di garanzia of November 2027, Pubblici esercizi FIPE art. 13.

Renewal of 5 June 2024 (p. 7): c. 10, with no agreement on the premio di
risultato by 31 October 2026 the employer pays with the November 2027 pay
A, B 186; 1, 2, 3 158; 4, 5 140; 6S, 6, 7 112, under cc. 5-8: c. 5 "in
proporzione alle giornate di effettiva prestazione lavorativa prestate [...]
nell'anno precedente", c. 6 in proportion to a part time; c. 11, after a
company or territorial agreement, "la somma di euro 140,00 a strumenti di
welfare", in proportion to a part time.  The days of 2026 are the days of
employment less the unpaid absence days over 365 (the maintainer decision of
2026-12-07 on the same words of Turismo art. 13 c. 5).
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
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts

_SINCE_2025 = date(2025, 1, 1)


def _november_2027(
    level: str = "4",
    hired: date = _SINCE_2025,
    *,
    unpaid_days: int = 0,
    hours: int | None = None,
    choice: str | None = None,
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            prior_year=PriorYearTaxFacts(
                unpaid_absence_days=unpaid_days, pay_above_ccnl=Decimal(0)
            ),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset({"ebt", "fondo_est"}),
                second_level_premium=False,
                second_level_elements=(),
                options={} if choice is None else {"guarantee_element": choice},
            ),
        )
    )
    return {
        e.entry_id.removesuffix("_2027-11-regular_evt0"): e.amount
        for e in result.ledger_entries
        if e.entry_id.endswith("_evt0")
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("level", "amount"),
    [("Qa", "186.00"), ("2", "158.00"), ("4", "140.00"), ("6s", "112.00")],
)
def test_the_amounts_of_comma_10(level: str, amount: str) -> None:
    """A full 2026 of work pays the amount of the level, in cash."""
    assert _november_2027(level) == {"cash": Decimal(amount)}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("hired", "unpaid_days", "hours", "amount"),
    [
        (_SINCE_2025, 0, 20, "70.00"),
        (_SINCE_2025, 73, None, "112.00"),
        (date(2026, 7, 2), 0, None, "70.19"),
    ],
    ids=["part-time", "unpaid-days", "hired-in-july"],
)
def test_the_proportions_of_commi_5_and_6(
    hired: date, unpaid_days: int, hours: int | None, amount: str
) -> None:
    """140 times the hours share, or the days of 2026 over 365 (292, 183)."""
    shares = _november_2027(hired=hired, unpaid_days=unpaid_days, hours=hours)

    assert shares == {"cash": Decimal(amount)}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("level", "choice", "shares"),
    [
        ("2", "welfare", {"ncb": Decimal("140.00")}),
        ("4", "not_due", {}),
    ],
    ids=["welfare", "no-platform"],
)
def test_the_welfare_of_comma_11(
    level: str, choice: str, shares: dict[str, Decimal]
) -> None:
    """Welfare is 140 at every level; no platform presented owes nothing."""
    assert _november_2027(level, choice=choice) == shares
