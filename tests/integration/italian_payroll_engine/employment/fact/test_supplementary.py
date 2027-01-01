"""The deferred supplementary average is reported only when it is needed."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.parametrize(
    "kind", [OvertimeKind.SUPPLEMENTARY, OvertimeKind.SUPPLEMENTARY_NIGHT]
)
def test_plain_hours_raise_one_nonblocking_notice(kind: OvertimeKind) -> None:
    """Both supplementary kinds elect deferred settlement with a plain rate."""
    hours = OvertimeEvent(
        date(2026, 4, 8), Decimal(1), kind=kind, multiplier=Decimal(1)
    )
    result = commercio_run(
        hours,
        hours,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(),
    )
    issues = [i for i in result.issues if i.code == "supplementary_average_unstated"]
    assert len(issues) == 1
    assert issues[0].capability == "base_salary"
    assert issues[0].status is CalculationStatus.PROVISIONAL
    assert issues[0].blocks is False
    assert issues[0].fact == "supplementary_average"
    assert "thirteenth, fourteenth and ferie" in issues[0].message


@pytest.mark.parametrize(
    ("ccnl", "average", "multiplier"),
    [
        ("vigilanza-privata-assiv", Decimal("8.49"), Decimal("1.00")),
        ("vigilanza-privata-assiv", Decimal(0), Decimal("1.00")),
        ("vigilanza-privata-assiv", None, Decimal("1.38")),
        ("commercio-confcommercio", None, Decimal("1.00")),
    ],
)
def test_no_notice_on_other_elections_or_agreements(
    ccnl: str, average: Decimal | None, multiplier: Decimal
) -> None:
    """The notice is absent with a stated average, immediate 38% or another CCNL."""
    hour = OvertimeEvent(
        date(2026, 4, 8),
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=multiplier,
    )
    result = commercio_run(
        hour,
        month=4,
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(supplementary_average=average),
    )
    assert "supplementary_average_unstated" not in {i.code for i in result.issues}
