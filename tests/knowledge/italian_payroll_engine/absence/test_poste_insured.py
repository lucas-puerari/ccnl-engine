"""Poste Italiane: maternity and workplace injury at 100% of the pay.

Level D, absent from Monday 12 to Wednesday 21 January 2026.

Maternity (art. 43 c. IX, p. 119): the leave withholds 637.23 of the month;
INPS pays 572.72 on December's 1,800.00 and the CCNL integrates the rest,
64.51, to the whole pay.

Injury (art. 50 c. V, pp. 127-128): the day of the injury is paid, the three
days after it at 100% (carenza, 3 x 70.80 = 212.41), then INAIL (297.38)
is integrated by 56.63 to the target of 354.01. With the carenza, the days
withheld (566.44) are paid within two cents of rounding a day. The INAIL base
includes x 14 / 12 for the 13th and 14th.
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
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    MaternityVariablePay,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("poste-italiane-k700")

_HIRED = date(2025, 1, 1)


def _decision(event: WorkEvent, capability: str) -> dict[str, object]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="poste-italiane-k700",
                level_code="D",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(1000)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}
    (decision,) = (d for d in result.decisions if d.capability == capability)
    assert decision.reason_code == "ccnl_treatment_applied"
    return dict(decision.inputs)


def test_maternity_is_integrated_to_the_whole_pay() -> None:
    """INPS 572.72 and the CCNL 64.51: the 637.23 withheld."""
    found = _decision(
        MaternityLeaveEvent(
            date(2026, 1, 12),
            date(2026, 1, 21),
            InpsSicknessBase(Decimal(1800), Decimal(0)),
        ),
        "maternity_leave",
    )

    assert (found["deduction"], found["indemnity"], found["integration"]) == (
        Decimal("637.23"),
        Decimal("572.72"),
        Decimal("64.51"),
    )


def test_maternity_includes_only_unit_productivity_variable_pay() -> None:
    """Nine of 26 quota units: 100 x 9/26 = 34.61538 more than 64.51.

    The fixed deduction stays 637.23 and INPS stays 572.72. The included
    variable raises the employer's top-up to 99.13; excluded 50 adds zero.
    """
    base = InpsSicknessBase(Decimal(1800), Decimal(0))
    found = _decision(
        MaternityLeaveEvent(
            date(2026, 1, 12),
            date(2026, 1, 21),
            base,
            (
                MaternityVariablePay("unit_productivity", Decimal(100)),
                MaternityVariablePay("individual_or_group_targets", Decimal(50)),
                MaternityVariablePay("work_performed", Decimal(50)),
            ),
        ),
        "maternity_leave",
    )
    excluded = _decision(
        MaternityLeaveEvent(
            date(2026, 1, 12),
            date(2026, 1, 21),
            base,
            (MaternityVariablePay("individual_or_group_targets", Decimal(50)),),
        ),
        "maternity_leave",
    )
    assert (found["deduction"], found["indemnity"], found["integration"]) == (
        Decimal("637.23"),
        Decimal("572.72"),
        Decimal("99.13"),
    )
    assert excluded["integration"] == Decimal("64.51")


def test_injury_pays_the_carenza_and_tops_inail_up() -> None:
    """Three days at 100%, then INAIL integrated to 100%.

    INAIL: 1,840.90 / 156 x 36 / 6 x 14 / 12 x 0.60 x 6 = 297.38.
    Top-up: 354.01 - 297.38 = 56.63.
    """
    found = _decision(
        WorkInjuryEvent(date(2026, 1, 12), date(2026, 1, 21)), "workplace_injury"
    )

    assert (found["carenza"], found["indemnity"], found["integration"]) == (
        Decimal("212.41"),
        Decimal("297.38"),
        Decimal("56.63"),
    )
    assert found["indemnity_advanced"] == "no"
    amounts = {k: Decimal(str(v)) for k, v in found.items() if isinstance(v, Decimal)}
    paid = amounts["carenza"] + amounts["indemnity"] + amounts["integration"]
    assert abs(paid - amounts["deduction"]) <= Decimal("0.02")
