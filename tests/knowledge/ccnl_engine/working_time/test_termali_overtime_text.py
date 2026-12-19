"""Aziende termali art. 24 (CCNL of 8 October 2024, PDF p. 40): overtime.

The table of maggiorazioni, column "Operai e Int." and "Impiegati": 1) diurno
40% and 40%; 4) nelle festività 50% and 65%; 6) notturno 55% and 65%; 9)
"Lavoro straordinario dei turnisti in aggiunta al lavoro notturno di 8 ore
iniziato alle 22" 50% and 50%.  The hourly quota is the monthly pay over
173.33 (art. 24 c. XII): March 2026, level 4 (operaio) 1,581.38 / 173.33 =
9.1235, level 2 (impiegato) 1,909.77 / 173.33 = 11.0181.  Two hours.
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
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2025, 1, 1)


def _paid(level: str, kind: OvertimeKind, *, turnista: bool | None = None) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(2),
                        kind=kind,
                        in_periodic_shift=turnista,
                    ),
                )
            ),
        )
    )
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))
    return amount


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "25.55"),
        (OvertimeKind.HOLIDAY, "27.37"),
        (OvertimeKind.NIGHT, "28.28"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_operai_column(kind: OvertimeKind, amount: str) -> None:
    """Level 4: 140%, 150% and 155% of 9.1235 for two hours."""
    assert _paid("4", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "30.85"),
        (OvertimeKind.HOLIDAY, "36.36"),
        (OvertimeKind.NIGHT, "36.36"),
    ],
    ids=["day", "holiday", "night"],
)
def test_the_impiegati_column(kind: OvertimeKind, amount: str) -> None:
    """Level 2: 140%, 165% and 165% of 11.0181 for two hours."""
    assert _paid("2", kind) == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"), [("4", "27.37"), ("2", "33.05")], ids=["operaio", "impiegato"]
)
def test_the_turnista_after_the_night_shift(level: str, amount: str) -> None:
    """Row 9: 50% for both columns, in place of row 6."""
    assert _paid(level, OvertimeKind.NIGHT, turnista=True) == Decimal(amount)
