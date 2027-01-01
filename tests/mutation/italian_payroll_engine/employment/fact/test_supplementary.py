"""The deferred supplementary average is reported only when it is needed."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.supplementary.rules import (
    supplementary_average_issue,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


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


@pytest.mark.parametrize(
    ("clause", "average", "events"),
    [
        (None, None, ("plain",)),
        (False, None, ("plain",)),
        (True, Decimal(0), ("plain",)),
        (True, Decimal("8.49"), ("plain",)),
        (True, None, ()),
        (True, None, ("weekday",)),
        (True, None, ("premium",)),
        (True, None, ("other", "premium")),
    ],
)
def test_no_notice_without_an_unstated_deferred_election(
    clause: bool | None, average: Decimal | None, events: tuple[str, ...]
) -> None:
    """No clause, explicit zero, other work or an immediate premium is exempt."""
    plain = OvertimeEvent(
        date(2026, 4, 8),
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    by_name = {
        "plain": plain,
        "weekday": OvertimeEvent(date(2026, 4, 8), Decimal(1), multiplier=Decimal(1)),
        "premium": OvertimeEvent(
            date(2026, 4, 8),
            Decimal(1),
            kind=OvertimeKind.SUPPLEMENTARY,
            multiplier=Decimal("1.38"),
        ),
        "other": SimpleNamespace(),
    }
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    work_rules=None
                    if clause is None
                    else SimpleNamespace(
                        deferred_supplementary_work=object() if clause else None
                    )
                )
            ),
            request=SimpleNamespace(
                supplementary_average=average,
                events=tuple(by_name[name] for name in events),
            ),
        ),
    )
    assert supplementary_average_issue(ctx) is None
