"""Polizia di Stato: stipends, functional allowance, overtime and shifts.

- D.P.R. 226/2026 art. 2, tables of the civil police: annual stipend on 12
  months.  Vice ispettore 25,623.65 (2026) and 25,886.87 (2027): 2135.30 and
  2157.24 a month; Commissario capo 30,912.70 and 31,230.26: 2576.06 and
  2602.52.
- D.P.R. 51/2009 art. 8 c. 2, annual assegno funzionale at 17, 27 and 32
  years: Vice ispettore 1,829.40 / 3,070.50 / 3,531.03 (152.45, 255.88,
  294.25 a month); agents 1,448.40 / 2,949.83 / 3,392.30, with 10.00 more
  at 17 years by D.P.R. 39/2018 art. 15 (121.53, 245.82, 282.69).
- D.P.R. 57/2022 art. 5: 12.00 a year more for the "coordinatore": the
  assistente capo after four years of the denomination.
- D.P.R. 226/2026 art. 6: overtime an hour, Vice ispettore feriale / night
  or festivo / festive night: 14.98 / 16.94 / 19.55 (2026) and 15.13 /
  17.11 / 19.74 (2027).  Three hours each.
- D.P.R. 57/2022 art. 16 c. 1: 5.00 an evening shift and 10.00 a night
  shift of the territory-control services.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.results import PeriodResult

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")


def _run(
    level: str,
    year: int = 2026,
    *,
    hired: date = date(2020, 1, 1),
    level_started_on: date | None = None,
    roles: frozenset[str] = frozenset(),
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    return regular_period(
        employment=Employment(
            ccnl_id="forze-polizia-ordinamento-civile",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            level_started_on=level_started_on,
            roles=roles,
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        year=year,
        month=3,
        events=events,
    )


@pytest.mark.parametrize(
    ("level", "year", "monthly"),
    [
        ("VICE_ISP", 2026, "2135.30"),
        ("VICE_ISP", 2027, "2157.24"),
        ("COMM_CAPO", 2026, "2576.06"),
        ("COMM_CAPO", 2027, "2602.52"),
    ],
)
def test_the_stipend_is_a_twelfth_of_the_table(
    level: str, year: int, monthly: str
) -> None:
    """D.P.R. 226/2026 art. 2: the annual stipend over 12."""
    items = _run(level, year).pay_items
    assert [i.amount for i in items if i.kind == "base_salary_earning"] == [
        Decimal(monthly)
    ]


@pytest.mark.parametrize(
    ("level", "hired_year", "started", "amount"),
    [
        ("VICE_ISP", 2009, None, "152.45"),
        ("VICE_ISP", 1999, None, "255.88"),
        ("VICE_ISP", 1994, None, "294.25"),
        ("AGENTE", 2009, None, "121.53"),
        ("AGENTE", 1999, None, "245.82"),
        ("AGENTE", 1994, None, "282.69"),
        ("ASSISTENTE_CAPO_COORD", 1999, date(2022, 3, 1), "246.82"),
        ("ASSISTENTE_CAPO_COORD", 1999, date(2022, 4, 1), "245.82"),
    ],
    ids=[
        "inspector_17",
        "inspector_27",
        "inspector_32",
        "agent_17",
        "agent_27",
        "agent_32",
        "coordinator_four_years",
        "coordinator_under_four",
    ],
)
def test_the_functional_allowance_of_the_month(
    level: str, hired_year: int, started: date | None, amount: str
) -> None:
    """March 2026: 17, 27 and 32 years of service from 1 March of the year."""
    result = _run(level, hired=date(hired_year, 3, 1), level_started_on=started)
    paid = [
        i.amount
        for i in result.pay_items
        if i.kind == "fixed_allowance_earning"
        and i.allowance_code.startswith("ASSEGNO_FUNZIONALE")
    ]
    assert sum(paid, Decimal(0)) == Decimal(amount)


@pytest.mark.parametrize(
    ("year", "kind", "amount"),
    [
        (2026, OvertimeKind.WEEKDAY, "44.94"),
        (2026, OvertimeKind.NIGHT, "50.82"),
        (2026, OvertimeKind.NIGHT_HOLIDAY, "58.65"),
        (2027, OvertimeKind.WEEKDAY, "45.39"),
        (2027, OvertimeKind.HOLIDAY, "51.33"),
        (2027, OvertimeKind.NIGHT_HOLIDAY, "59.22"),
    ],
)
def test_three_hours_of_overtime_at_the_amount_of_the_rank(
    year: int, kind: OvertimeKind, amount: str
) -> None:
    """D.P.R. 226/2026 art. 6: a fixed amount an hour."""
    event = OvertimeEvent(date(year, 3, 10), Decimal(3), kind=kind)
    added = (
        _run("VICE_ISP", year, events=(event,)).period_gross
        - _run("VICE_ISP", year).period_gross
    )
    assert added == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "shifts", "amount"),
    [(ShiftKind.NIGHT, 7, "70.00"), (ShiftKind.DAY, 6, "30.00")],
    ids=["night", "evening"],
)
def test_the_allowance_of_the_territory_control_shifts(
    kind: ShiftKind, shifts: int, amount: str
) -> None:
    """D.P.R. 57/2022 art. 16 c. 1: by the shift, on top of the monthly pay."""
    roles = frozenset({"territory_control"})
    event = ShiftWorkEvent(date(2026, 3, 10), kind=kind, shifts=shifts)
    added = (
        _run("AGENTE", roles=roles, events=(event,)).period_gross
        - _run("AGENTE", roles=roles).period_gross
    )
    assert added == Decimal(amount)
