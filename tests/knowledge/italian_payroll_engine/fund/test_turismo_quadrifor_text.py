"""Quadrifor for the quadri of the Turismo (Federalberghi) CCNL.

Federalberghi copy of the 2010 text (sha256 efa7c43d517c), art. 146, PDF
p. 135: "Il contributo annuo a favore di Quadrifor è pari a euro 75,00, di
cui euro 50,00 a carico dell'azienda ed euro 25,00 a carico del Quadro."
C. 3 leaves the start to a convention that was not found, so the fund is
posted only when the employer names it.

A quadro A, June 2026: a twelfth a month, 50 / 12 = 4.17 and 25 / 12 = 2.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.fund.health.default.policies import ON_STATEMENT
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_HIRED = date(2025, 1, 1)


def _june(
    funds: frozenset[str] | None,
    level: str = "A",
    ccnl_id: str = "turismo-federalberghi",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )


def _posted(result: PeriodResult) -> list[Decimal]:
    return sorted(
        i.amount for i in result.pay_items if i.item_id.startswith("quadrifor")
    )


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    "ccnl_id", ["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"]
)
def test_a_twelfth_of_each_share_when_named(ccnl_id: str) -> None:
    """2.08 from the quadro and 4.17 from the firm."""
    result = _june(frozenset({"quadrifor"}), ccnl_id=ccnl_id)

    assert _posted(result) == [Decimal("2.08"), Decimal("4.17")]


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("level", "named"),
    [("A", "covelco, quadrifor"), ("4", "covelco")],
    ids=["A", "4"],
)
def test_unnamed_it_is_a_notice_for_the_quadri_alone(level: str, named: str) -> None:
    """Nothing posted; the notice names Quadrifor to a quadro only."""
    result = _june(None, level)

    assert _posted(result) == []
    (notice,) = [i for i in result.issues if i.code == ON_STATEMENT]
    assert not notice.blocks
    assert notice.message.startswith(f"the CCNL provides for {named} and ")
