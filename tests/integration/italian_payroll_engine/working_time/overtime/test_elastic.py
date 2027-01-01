"""Part-time hours under an elastic clause: Federmeccanica art. 4.

"Nel caso di variazione della collocazione temporale della prestazione [...]
per le ore oggetto di modifica una maggiorazione [...] pari al 10%"; "per le
ore di lavoro prestate in aumento [...] pari al 15%".  D1, hourly 10.0695:
10 moved hours take 10.07, 10 added hours 115.80.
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
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkPattern,
)
from tests.integration.italian_payroll_engine.working_time.overtime.supplementary.test_supplementary import (  # noqa: E501
    _pay,
    _run,
)

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, Decimal("10.07")),
        (OvertimeKind.ELASTIC_INCREASE, Decimal("115.80")),
    ],
)
def test_the_elastic_hours_take_their_premium(kind: OvertimeKind, pay: Decimal) -> None:
    """Moved hours: the 10% alone; added hours: paid at 115%."""
    event = OvertimeEvent(_DAY, hours=Decimal(10), kind=kind)
    assert _pay(_run("metalmeccanico-federmeccanica", "D1", event)) == pay


def test_a_ccnl_without_the_clause_has_no_band() -> None:
    """Alimentari sets no elastic band: the rate is the caller's."""
    event = OvertimeEvent(_DAY, hours=Decimal(10), kind=OvertimeKind.ELASTIC_PLACEMENT)
    with pytest.raises(MissingRuleError, match="elastica_collocazione"):
        _run("alimentari-federalimentare", "3", event)


@pytest.mark.parametrize(
    ("hours", "limited"),
    [((8, 8, 4, 0, 0, 0, 0), True), ((4, 4, 4, 4, 4, 0, 0), False), (None, False)],
)
def test_the_yearly_share_limits_a_vertical_part_time_alone(
    hours: tuple[int, ...] | None, *, limited: bool
) -> None:
    """Autoscuole: the 201st elastic hour of 1,000 agreed is past the fifth."""
    week = None if hours is None else tuple(Decimal(h) for h in hours)
    event = OvertimeEvent(
        date(2026, 2, 10),
        hours=Decimal(2),
        kind=OvertimeKind.ELASTIC_INCREASE,
        yearly_overtime_hours_before=Decimal(199),
        agreed_annual_hours=Decimal(1000),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 2)),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                work_pattern=None if week is None else WorkPattern(weekday_hours=week),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    codes = {i.code for i in result.issues}
    assert ("elastic_annual_limit_passed" in codes) is limited
