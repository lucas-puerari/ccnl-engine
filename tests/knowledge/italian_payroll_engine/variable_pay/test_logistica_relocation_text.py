"""Logistica art. 33 c. 4: the diaria of a transfer.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 52: "È inoltre dovuta
la diaria, una tantum, nella misura di una intera retribuzione globale
mensile, e, per i lavoratori con famiglia, un quarto della retribuzione
mensile per ogni familiare a carico che si trasferisca con il lavoratore".

June 2026, no scatti, the EDR of 2021 left out ("non avrà incidenza su alcun
istituto contrattuale", p. 83).  Level 3S: 1,970.37 + 30.00 of EPA = 2,000.37;
with one of the family x 1.25 = 2,500.46, with three x 1.75 = 3,500.65.  Level
B3: 1,970.37 + 40.00 = 2,010.37; 2,512.96 and 3,518.15.  Art. 51 c. 7 TUIR
leaves out half, up to 1,549.37 a year: 1,250.23 and 1,256.48 with one,
1,549.37 with three.  The list of art. 37 c. 2 for the TFR is closed and does
not name it.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_HIRED = date(2026, 1, 1)


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("ccnl", "level", "legacy", "children", "amount", "exempt"),
    [
        (_STAFF, "3S", False, 0, "2500.46", "1250.23"),
        (_STAFF, "3S", False, 2, "3500.65", "1549.37"),
        (_STAFF, "3S", True, 0, "2500.46", "1250.23"),
        (_TRAVEL, "B3", None, 0, "2512.96", "1256.48"),
        (_TRAVEL, "B3", None, 2, "3518.15", "1549.37"),
    ],
    ids=[
        "section-one-one",
        "section-one-three",
        "section-two-one",
        "driver-one",
        "driver-three",
    ],
)
def test_the_diaria_of_a_transfer(
    ccnl: str,
    level: str,
    legacy: bool | None,
    children: int,
    amount: str,
    exempt: str,
) -> None:
    """A month of pay and a quarter for the spouse and for each child."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            facts=PeriodFacts(
                events=(
                    TravelAllowanceEvent(
                        date(2026, 6, 10),
                        days=1,
                        outside_municipality=True,
                        meals_lodging="none",
                        relocation=True,
                        dependants=1,
                        dependent_children=children,
                    ),
                ),
            ),
        )
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    exempt_part = decision.inputs["exempt_amount"]

    assert exempt_part == Decimal(exempt)
    assert decision.amount == Decimal(amount) - Decimal(exempt)
    assert decision.inputs["tfr_base"] == "none"
