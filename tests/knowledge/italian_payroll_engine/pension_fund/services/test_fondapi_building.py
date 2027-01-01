"""Fondapi on the CCNL PMI edili Confapi Aniem.

Fondapi, Scheda 'I destinatari e i contributi', CCNL PMI EDILI ED AFFINI:
worker minimum 1.10% and employer 1.10% of the "Retribuzione TFR", plus a
"Contributo mensile di euro 8 (riparametrati su base 100) per tutti i
lavoratori", "aumentato di euro 2,00 a parametro 100 (operaio comune) a
partire dal 1° ottobre 2019": 10 EUR at parametro 100.

The minima of the table of 1 April 2025 follow the parametri 100, 117, 130,
140, 150, 180, 200 of levels 1 to 7 (1087.99 x 1.30 = 1414.387 for level
3): 10.00, 11.70, 13.00, 14.00, 15.00, 18.00, 20.00 EUR a month.

Level 3 in January 2026: 1414.38 minimum + 520.00 contingenza + 10.33 EDR =
1944.71, and 1934.38 in the TFR, whose list has no EDR.  Not enrolled: 13.00
employer, solidarity 1.30.  Enrolled at 1.10%: employer 1934.38 x 1.10% =
21.27818 -> 21.28, plus 13.00 = 34.28; employee 21.28; solidarity 3.428 -> 3.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("edilizia-pmi-confapi-aniem"),
]

_EDILI = "edilizia-pmi-confapi-aniem"
_PARTIAL = "edilizia-pmi-confapi-aniem/contractual_fund_partial"


def _january(
    pension: PensionFundEnrolment | NoPensionFund | None,
    level: str = "3",
    period: EmploymentPeriod | None = None,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_EDILI,
        level_code=level,
        seniority=new_hire(),
        pension_fund=pension,
        contract_type=Permanent(),
        employment_period=period,
    )
    return regular_period(employment=employment, current_year=employment_only())


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


def _decision_inputs(result: PeriodResult) -> dict[str, object]:
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    return {"reason": decision.reason_code, **decision.inputs}


@pytest.mark.parametrize(
    ("level", "expected"),
    [("1", "10.00"), ("2", "11.70"), ("3", "13.00"), ("7", "20.00")],
)
def test_owed_without_enrolment(level: str, expected: str) -> None:
    """A worker not enrolled is owed 10 EUR riparametrati on the level."""
    result = _january(NoPensionFund(), level)
    assert _decision_inputs(result)["reason"] == "contractual_only"
    assert _entry(result, "pension_fund_employer") == Decimal(expected)
    assert _PARTIAL not in {
        limitation.id for limitation in result.assurance.limitations
    }


def test_added_to_the_ordinary_contributions() -> None:
    """Enrolled at 1.10%: 21.28 + 13.00 = 34.28 employer, 21.28 employee."""
    result = _january(
        PensionFundEnrolment("FONDAPI", Decimal("0.011"), tfr_to_fund=True)
    )
    inputs = _decision_inputs(result)
    assert inputs["contractual"] == Decimal("13.00")
    assert _entry(result, "pension_fund_employer") == Decimal("34.28")
    assert _entry(result, "pension_fund_employee") == Decimal("21.28")
    assert inputs["solidarity"] == Decimal("3.43")


def test_solidarity_on_the_contractual_part() -> None:
    """Not enrolled: the 13.00 bears 10% solidarity, 1.30."""
    result = _january(NoPensionFund())
    assert _decision_inputs(result)["solidarity"] == Decimal("1.30")


@pytest.mark.parametrize(
    ("hired", "expected"), [(15, "13.00"), (17, "13.00"), (20, "0")]
)
def test_partial_month_needs_15_days(hired: int, expected: str) -> None:
    """Allegato Y: in full with 15 calendar days in the month (17-31), none below."""
    result = _january(
        NoPensionFund(), period=EmploymentPeriod(started_on=date(2026, 1, hired))
    )
    assert _entry(result, "pension_fund_employer") == Decimal(expected)
    assert _PARTIAL not in {
        limitation.id for limitation in result.assurance.limitations
    }
