"""Edilizia ANCE Art. 21 B: the indennità di cantiere ferroviario.

Level 2 operaio in Milano, March 2026, 160 hours: the Art. 24 point 3 hour
is 11.891850 (minimo 1,307.31 and ex contingenza 516.43 over 173, plus the
indennità territoriale 1.35), the base of 160 hours 1,902.70 and 15% of it
285.405, 285.41, in the TFR base.  The overtime hours are hours worked; the paid
festività are not.  The indennità absorbs the Art. 21 A diaria.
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
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.hourly.base.rules import (
    overtime_worked_hours,
    percentage_due,
)
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 10)
_RAIL = frozenset({"armamento_ferroviario"})


def _run(
    *events: WorkEvent,
    roles: frozenset[str] = _RAIL,
    holidays: PaidHolidayDays | None = None,
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=roles,
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(160)),
                paid_holiday_days=holidays,
                work_province="IT-MI",
                presence_days=20,
                events=events,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _railway(result: PeriodResult) -> Decimal | None:
    found = [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("cantiere_ferroviario_")
    ]
    return found[0] if found else None


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == "tfr" and d.reason_code == "accrued"
    ]
    return Decimal(decision.inputs["base"])


def test_the_railway_worker_is_paid_15_percent_of_the_hours_worked() -> None:
    """15% of 1,902.70, in the TFR base; nothing without the role."""
    result = _run()
    other = _run(roles=frozenset())

    assert _railway(result) == Decimal("285.41")
    assert _railway(other) is None
    assert _tfr_base(result) - _tfr_base(other) == Decimal("285.41")


def test_the_overtime_hours_are_hours_worked() -> None:
    """170 hours worked: 11.891850 x 170 = 2,021.61, 15% = 303.24."""
    result = _run(OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY))

    assert _railway(result) == Decimal("303.24")


def test_the_paid_holidays_are_not_hours_worked() -> None:
    """A festività adds 8 paid hours, not hours worked: still 285.41."""
    result = _run(holidays=PaidHolidayDays(1))

    assert _railway(result) == Decimal("285.41")


def test_the_railway_allowance_absorbs_the_diaria() -> None:
    """Art. 21 B: no 10% diaria for the railway worker on a day trip."""
    trip = TravelAllowanceEvent(
        _DAY, 1, True, "none", overnight=False, worked_hours=Decimal(8)
    )
    rail = _run(trip)
    other = _run(trip, roles=frozenset())

    def diaria(result: PeriodResult) -> Decimal:
        (amount,) = [
            i.amount
            for i in result.pay_items
            if i.item_id.startswith("2026-03-regular_evt0")
        ]
        return amount

    assert diaria(rail) == Decimal("0.00")
    assert diaria(other) > Decimal(0)


def test_a_role_percentage_needs_the_role() -> None:
    """The role gate of a percentage, with unknown roles too."""
    spec = bundled_repository().load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None
    (rail,) = [p for p in spec.percentages if p.code == "CANTIERE_FERROVIARIO"]

    assert percentage_due(rail, Permanent(), _DAY, _RAIL)
    assert not percentage_due(rail, Permanent(), _DAY, frozenset({"caposquadra"}))
    assert not percentage_due(rail, Permanent(), _DAY, None)
    assert rail.worked_hours_only
    assert rail.role == "armamento_ferroviario"


def test_the_overtime_worked_beyond_the_paid_hours() -> None:
    """Overtime hours count, the premium-only kinds and other events do not."""
    events = (
        OvertimeEvent(_DAY, Decimal(3)),
        OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.ELASTIC_PLACEMENT),
        TravelAllowanceEvent(_DAY, 1, True, "none"),
    )

    assert overtime_worked_hours(events) == Decimal(3)
    assert overtime_worked_hours(()) == Decimal(0)


def test_napoli_reads_its_indennita_territoriale_alone() -> None:
    """Napoli: ITS 1.29 an hour, mensa and trasporto out of the base.

    (1,307.31 + 516.43) / 173 + 1.29 = 11.831850; 160 hours 1,893.10;
    15% = 283.965, 283.97.
    """
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=_RAIL,
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(160)),
                work_province="IT-NA",
                presence_days=20,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )

    assert _railway(result) == Decimal("283.97")
