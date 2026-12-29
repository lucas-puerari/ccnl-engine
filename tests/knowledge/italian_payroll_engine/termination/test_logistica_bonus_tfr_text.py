"""Logistica: the second-level bonus in the TFR, art. 37 c. 2.

Testo unico of 25 September 2025, p. 54: the base of the TFR is made of
"erogazioni di cui all'art. 38, salvo che l'esclusione dal T.F.R. sia prevista
dagli accordi di secondo livello".  A bonus of 1,000 adds 1,000 to the base,
74.07 of yearly quota (/ 13.5).  Commercio says nothing: its bonus stays out.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BonusEvent, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)
_STAFF = "logistica-trasporto-confetra"
_DRIVER = "logistica-trasporto-confetra-viaggiante"


def _run(ccnl_id: str, *events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3" if ccnl_id == _STAFF else "C3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _base(result: PeriodResult) -> Decimal:
    """Return the TFR base of a run.

    Returns:
        Its amount.
    """
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(tfr.inputs["base"]))


def _bonus(ccnl_id: str, tfr_relevant: bool | None) -> tuple[Decimal, bool]:
    """Pay 1,000 EUR of productivity bonus.

    Returns:
        What it adds to the TFR base, and whether the run asks for the
        agreement.
    """
    event = BonusEvent(
        date(2026, 6, 15),
        Decimal(1000),
        kind="productivity_bonus",
        tfr_relevant=tfr_relevant,
    )
    result = _run(ccnl_id, event)
    codes = {i.code for i in result.issues}
    return (
        _base(result) - _base(_run(ccnl_id)),
        "second_level_bonus_tfr_unstated" in codes,
    )


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_bonus_of_the_staff() -> None:
    """In by the CCNL, with a notice; out when the agreement says so."""
    assert _bonus(_STAFF, None) == (Decimal(1000), True)
    assert _bonus(_STAFF, True) == (Decimal(1000), False)
    assert _bonus(_STAFF, False) == (Decimal(0), False)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_bonus_of_the_driver() -> None:
    """The same clause."""
    assert _bonus(_DRIVER, None) == (Decimal(1000), True)
    assert _bonus(_DRIVER, False) == (Decimal(0), False)
