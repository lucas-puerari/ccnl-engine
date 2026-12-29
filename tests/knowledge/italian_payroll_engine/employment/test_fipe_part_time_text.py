"""FIPE art. 79 c. 5 (CCNL 8 February 2018, PDF p. 80) for part-time workers.

"il conguaglio relativo alla tredicesima mensilità, alla quattordicesima
mensilità, alla retribuzione del periodo di ferie ed al trattamento di fine
rapporto avverrà, in via forfetaria, applicando al compenso per il lavoro
supplementare la maggiorazione percentuale del trenta per cento."  The
renewal of 5 June 2024 (p. 14) adds only c. 6.  Level 4, 20 of 40 hours,
March 2026: the hour is 1,652.69 / 172 (art. 160) = 9.6087; two
supplementary hours with 30% = 24.98.

Arts. 82 cc. 6-7 (PDF pp. 81-82): hours moved under an elastic clause take
"la sola maggiorazione dell'1,5%" (two hours: 0.29); hours added take
"30% + 1,5%" on the hour they add (two hours: 25.27).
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
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HIRED = date(2025, 1, 1)


def _supplementary_pay(
    hours: str, kind: OvertimeKind = OvertimeKind.SUPPLEMENTARY
) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(hours),
                        kind=kind,
                    ),
                )
            ),
        )
    )
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(("hours", "amount"), [("2", "24.98"), ("5", "62.46")])
def test_supplementary_hours_carry_the_flat_thirty_percent(
    hours: str, amount: str
) -> None:
    """The hour at the full-time hourly pay, plus 30% for the deferred items."""
    assert _supplementary_pay(hours) == [Decimal(amount)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, "0.29"),
        (OvertimeKind.ELASTIC_INCREASE, "25.27"),
    ],
    ids=["moved", "added"],
)
def test_elastic_clause_hours(kind: OvertimeKind, amount: str) -> None:
    """Moved hours take the 1.5% alone; added hours the hour plus 31.5%."""
    assert _supplementary_pay("2", kind) == [Decimal(amount)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_weekend_part_time_of_eight_hours_is_paid_by_its_share() -> None:
    """Eight weekend hours of level 6 in March 2026: 1,458.31 x 8 / 40 = 291.66.

    Art. 84 c. 1 (PDF p. 82): "contratti di lavoro a tempo parziale della
    durata di almeno otto ore settimanali, per il fine settimana" with
    students and recipients of income support, below the 15-hour floor of
    art. 78 c. 2; the pay follows the share of the 40-hour week.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(8)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ] == [Decimal("291.66")]
