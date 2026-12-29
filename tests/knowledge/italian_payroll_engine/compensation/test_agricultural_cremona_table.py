"""Operai agricoli: the table of Cremona in force from June 2026.

Published by the Libera Associazione Agricoltori Cremonesi, sha256
af87f926283e819316ed248ed688bc60f079e219ad2723e98d72549f65df6158: for each profile
and each step of seniority the month, the hour, an hour of overtime (25%), of a
holiday (35%) and of overtime on a holiday (40%), the day of sickness taken off (the
month over 26) and a midweek holiday worked (the day at 135%); for the fixed-term
workers the same hours and the TFR of an hour, ordinary and of overtime.

The month of the table is the wage of the province with the increments in: the run
takes the excess of the first column over the minimo di area and counts the steps.
The capo operaio and the capo bergamino are left out: their step, 13.35 and 13.24, is
of the province alone.  The table prints no month of a fixed-term worker: 11.312 and
9.941 an hour are the wages the four hours it prints come from.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    otd_run,
    posted,
    provincial,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.inputs import SecondLevelElement

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_MINIMO = {"Area1": D("1533.00"), "Area2": D("1398.09")}
_JUNE = date(2026, 6, 1)
_DAY = date(2026, 6, 10)
_SUNDAY = date(2026, 6, 7)
_REPUBBLICA = date(2026, 6, 2)
_HOUR, _WORKDAY = D(1), D("6.5")

_SUPER = ("Area1", "specialized_super")
_SPECIALISED = ("Area1", None)
_QUALIFIED_SUPER = ("Area2", "qualified_super")
_QUALIFIED = ("Area2", None)
#: By step: month, hour, 25%, 35%, 40%, day of sickness, midweek holiday; the sign
#: is of a cent of rounding between the table and the run.
_ROWS = {
    _SUPER: (
        "2043.46 12.09 15.11 16.32 16.93 78.59 106.10",
        "2056.24 12.17 15.21 16.43 17.04- 79.09- 106.77",
        "2069.02 12.24 15.30 16.52 17.14 79.58- 107.43",
        "2081.80 12.32 15.40 16.63 17.25 80.07- 108.09",
        "2094.58 12.39 15.49 16.73 17.35 80.56 108.76",
        "2107.36 12.47 15.59 16.83 17.46 81.05 109.42",
    ),
    _SPECIALISED: (
        "1926.29 11.40 14.25 15.39 15.96 74.09 100.02",
        "1938.79 11.47 14.34 15.48+ 16.06 74.57 100.67",
        "1951.29 11.55 14.44- 15.59 16.17- 75.05 101.32",
        "1963.79 11.62 14.53 15.69 16.27 75.53 101.97",
        "1976.29 11.69 14.61+ 15.78 16.37 76.01 102.61",
        "1988.79 11.77 14.71 15.89 16.48 76.49 103.26",
    ),
    _QUALIFIED_SUPER: (
        "1790.27 10.59 13.24 14.30 14.83 68.86- 92.96",
        "1802.20 10.66 13.33 14.39 14.92+ 69.32- 93.58",
        "1814.13 10.73 13.41+ 14.49 15.02+ 69.77 94.19",
        "1826.06 10.81 13.51 14.59 15.13 70.23 94.81",
        "1837.99 10.88 13.60- 14.69 15.23 70.69 95.43",
        "1849.92 10.95 13.69- 14.78 15.33- 71.15- 96.05",
    ),
    _QUALIFIED: (
        "1691.70 10.01 12.51 13.51 14.01 65.07- 87.84",
        "1703.06 10.08 12.60 13.61 14.11 65.50 88.43",
        "1714.42 10.14 12.68 13.69 14.20 65.94- 89.02",
        "1725.78 10.21 12.76 13.78 14.29+ 66.38- 89.61",
        "1737.14 10.28 12.85 13.88 14.39 66.81 90.19",
        "1748.50 10.35 12.94- 13.97 14.49- 67.25- 90.79",
    ),
}
_CASES = [
    pytest.param(profile, step, line, id=f"{profile[1] or profile[0]}-{step}")
    for profile, lines in _ROWS.items()
    for step, line in enumerate(lines)
]


def _figure(printed: str) -> Decimal:
    """Return what the run pays: a cent more with ``+``, less with ``-``.

    The table multiplies the hour it has rounded, the run the month over 169; the
    run rounds the minimo, the step and the provincial wage of a day each.

    Returns:
        The figure of the table with its cent.
    """
    cents = {"+": D("0.01"), "-": D("-0.01")}
    return D(printed.rstrip("+-")) + cents.get(printed[-1], D(0))


def _excess(area: str, month: Decimal) -> SecondLevelElement:
    return provincial(str(month - _MINIMO[area]), since=_JUNE)


@pytest.mark.parametrize(("profile", "step", "line"), _CASES)
def test_a_permanent_worker(
    profile: tuple[str, str | None], step: int, line: str
) -> None:
    """The month of each step, and an hour or a day of each kind of work."""
    area, role = profile
    first = D(_ROWS[profile][0].split()[0])
    events = (
        OvertimeEvent(_DAY, _HOUR),
        HolidayWorkEvent(_SUNDAY, hours=_HOUR),
        OvertimeEvent(_DAY, _HOUR, kind=OvertimeKind.HOLIDAY),
        SicknessEpisode("day", _DAY, _DAY, inps_recognized=True),
        HolidayWorkEvent(_REPUBBLICA, hours=_WORKDAY),
    )
    found = posted(
        agri_run(
            *events,
            month=6,
            level=area,
            roles=frozenset({role} if role else ()),
            element=_excess(area, first),
            seniority=SeniorityFact.since(
                date(2025 - 2 * step, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
        )
    )
    month = sum(
        found.get(name, D(0))
        for name in ("base_salary", "seniority", "allowance_contratto_provinciale")
    )

    paid = [
        month,
        found["evt1_hours"],
        found["evt0"],
        found["evt1"] + found["evt1_hours"],
        found["evt2"],
        found["evt3_abs"],
        found["evt4"] + found["evt4_hours"],
    ]
    assert paid == [_figure(value) for value in line.split()]


@pytest.mark.parametrize(
    ("area", "hourly", "printed"),
    [
        ("Area1", "11.312", "14.76 17.58 18.71 19.28 0.98 1.13"),
        ("Area2", "9.941", "12.97 15.45 16.45 16.94 0.86 0.99"),
    ],
    ids=["specializzati", "qualificati"],
)
def test_a_fixed_term_worker(area: str, hourly: str, printed: str) -> None:
    """The hours with the terzo elemento, 8.63% whole, 10% of the overtime.

    A hundred ordinary hours and a hundred of each kind, to read them to the cent.
    The TFR of the overtime is that of the hours stated not occasional: the table
    prints it for all of them.
    """
    many = D(100)

    def month(*events: WorkEvent) -> tuple[Decimal, Decimal]:
        element = _excess(area, D(hourly) * 169)
        run = otd_run("100", *events, month=6, level=area, element=element)
        return run.period_gross, posted(run)["tfr"]

    plain = month()
    overtime = month(OvertimeEvent(_DAY, many, non_occasional=True))
    holiday = month(HolidayWorkEvent(_SUNDAY, hours=many))
    both = month(OvertimeEvent(_DAY, many, kind=OvertimeKind.HOLIDAY))

    hours = [
        plain[0],
        overtime[0] - plain[0],
        holiday[0],
        both[0] - plain[0],
        plain[1],
        overtime[1] - plain[1],
    ]
    paid = [(h / many).quantize(D("0.01"), ROUND_HALF_UP) for h in hours]
    assert paid == [D(value) for value in printed.split()]
