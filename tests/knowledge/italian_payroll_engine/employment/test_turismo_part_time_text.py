"""Turismo arts. 70 c. 5 and 74-76 (CCNL 20 February 2010, PDF pp. 97-99).

Art. 70 c. 5: "il conguaglio relativo alla gratifica natalizia, alla
gratifica di ferie, alla retribuzione del periodo di ferie ed al trattamento
di fine rapporto avverrà, in via forfetaria, applicando al compenso per il
lavoro supplementare la maggiorazione percentuale del trenta per cento."
Art. 74 c. 3: moved hours take "la sola maggiorazione dell'1,5%"; art. 75
c. 2: added hours are paid "con la quota oraria della retribuzione e la
maggiorazione [...] del 31,5% (30% + 1,5%)".  Level 4, 20 of 40 hours,
March 2026: the hour is 1,660.69 / 172 = 9.6552.  Two supplementary hours
with 30% = 25.10, five = 62.76; two moved hours 0.29; two added hours 25.39.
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
                ccnl_id="turismo-federalberghi",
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


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(("hours", "amount"), [("2", "25.10"), ("5", "62.76")])
def test_supplementary_hours_carry_the_flat_thirty_percent(
    hours: str, amount: str
) -> None:
    """The hour at the full-time hourly pay, plus 30% for the deferred items."""
    assert _supplementary_pay(hours) == [Decimal(amount)]


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, "0.29"),
        (OvertimeKind.ELASTIC_INCREASE, "25.39"),
    ],
    ids=["moved", "added"],
)
def test_elastic_clause_hours(kind: OvertimeKind, amount: str) -> None:
    """Moved hours take the 1.5% alone; added hours the hour plus 31.5%."""
    assert _supplementary_pay("2", kind) == [Decimal(amount)]
