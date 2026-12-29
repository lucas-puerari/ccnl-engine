"""Informatica PMI (Unimatica): the premiums on the hours, the hours bank, the calls.

Table from 1 January 2022 (renewal of 9 March 2021, pp. 11-12; printed edition,
art. 41 p. 90): "Flessibilità 10%", "Turni diurni 6%", "Turni notturni 24%",
"straordinario feriale 31%", "Maggiorazioni straordinario non collegato con
normale orario lavoro: a) se diurno, con minimo di due ore di retribuzione 31%
b) se notturno, con minimo di tre ore di retribuzione 61%".  Art. 42 (p. 92):
"la maggiorazione omnicomprensiva pari al 50% di quella prevista per il lavoro
straordinario" on the hours of the "Banca ore".

Part time, art. 29 (pp. 48-49), "sulla retribuzione di cui art. 116 (minimi di
salario e stipendio)": 10% on the hours moved, 22% on the hours added, 10 points
more under five working days of notice; past 30% of the hours of the year "una
maggiorazione del 30 % sulla retribuzione di cui all'art. 41".

Standby, art. 98 (p. 165): "un compenso specifico pari al 7% se feriale e al 10
% se festivo" for each hour; the work on a call at 15, 27 and 30% from remote,
30, 54 and 60% on site, "ad ogni effetto onnicomprensivi".

Impiegato of level 5 hired in 2020, September 2026: 2,065.18 + 40.29 = 2,105.47,
an hour of 169 12.4584; the hour of the minimo 2,065.18 / 169 = 12.22.  The table
names no base for the shifts of the sector: the hour of the month too.

The firm outside the bilateral funds pays 25.00 more a month, "che incide su tutti
gli istituti retributivi di legge e contrattuali [...] escluso il TFR" (art. 7,
p. 21): an hour of (2,105.47 + 25.00) / 169 = 12.6063, four of overtime 66.06.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_DAY = date(2026, 9, 8)
_SUNDAY = date(2026, 9, 6)
_REMOTE, _SITE = SeparateWorkKind.ON_CALL_REMOTE, SeparateWorkKind.ON_CALL_ON_SITE
_DETACHED = SeparateWorkKind.DETACHED_OVERTIME
_TIMES = SeparateWorkTime
_FUNDS = frozenset({"enfea_salute", "bilateralita_confapi"})


def _run(
    *events: WorkEvent,
    hours: int = 39,
    month: int = 9,
    funds: frozenset[str] = _FUNDS,
) -> PeriodResult:
    return run(
        month,
        *events,
        ccnl="informatica-pmi-unimatica",
        level="5",
        hired=date(2020, 1, 1),
        week=(hours, 39),
        category=IMPIEGATO,
        roles=frozenset(),
        funds=funds,
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "evt" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("funds", "amount"),
    [
        pytest.param(_FUNDS, "65.28", id="in-the-funds"),
        pytest.param(frozenset({"enfea_salute"}), "66.06", id="firm-out"),
    ],
)
def test_the_element_of_the_firm_out_of_the_funds_is_in_the_hour(
    funds: frozenset[str], amount: str
) -> None:
    """Four hours at 31%."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.WEEKDAY)

    assert _paid(_run(event, funds=funds)) == Decimal(amount)


def _tfr(result: PeriodResult) -> Decimal:
    return next(i.amount for i in result.pay_items if i.item_id.startswith("tfr_"))


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        pytest.param("elastica_collocazione", "4.89", id="moved-10"),
        pytest.param("elastica_collocazione_breve_preavviso", "9.78", id="moved-20"),
        pytest.param("elastica_aumento", "60.59", id="added-22"),
        pytest.param("elastica_aumento_breve_preavviso", "65.48", id="added-32"),
    ],
)
def test_the_elastic_clauses_of_a_part_time(kind: str, amount: str) -> None:
    """Four hours of 20 in 39: 48.88 of minimo, the hours added 49.83 more."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind(kind))

    assert _paid(_run(event, hours=20)) == Decimal(amount)


@pytest.mark.parametrize(
    ("before", "amount"),
    [
        pytest.param(0, "60.59", id="within-the-share"),
        pytest.param(312, "64.78", id="past-the-share"),
    ],
)
def test_the_supplementary_hours_of_a_part_time(before: int, amount: str) -> None:
    """1,040 hours a year, 312 of them the 30%: 49.83 + 10.75, then 49.83 x 1.30."""
    event = OvertimeEvent(
        _DAY,
        Decimal(4),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(before),
        agreed_annual_hours=Decimal(1040),
    )

    assert _paid(_run(event, hours=20)) == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(OvertimeEvent(_DAY, Decimal(4)), "65.28", id="overtime-31"),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(4), banked=True), "7.72", id="banked-half-of-31"
        ),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.MULTIWEEK),
            "4.98",
            id="flexible-10",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY),
            "5.98",
            id="day-shift-6",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            "23.92",
            id="night-shift-24",
        ),
        pytest.param(
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            "54.82",
            id="sunday-55",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
            ),
            "30.90",
            id="sunday-with-rest-31",
        ),
    ],
)
def test_the_premiums_of_the_table(event: WorkEvent, amount: str) -> None:
    """All on the hour of the month, 12.4584 with three scatti."""
    assert _paid(_run(event)) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "time", "hours", "amount"),
    [
        pytest.param(_DETACHED, _TIMES.DAY, 1, "32.64", id="two-hours-at-least"),
        pytest.param(_DETACHED, _TIMES.DAY, 5, "81.60", id="five-hours"),
        pytest.param(_DETACHED, _TIMES.NIGHT, 2, "60.17", id="three-hours-at-night"),
        pytest.param(_REMOTE, _TIMES.DAY, 2, "28.65", id="remote-15"),
        pytest.param(_REMOTE, _TIMES.NIGHT, 1, "15.82", id="remote-night-27"),
        pytest.param(_REMOTE, _TIMES.HOLIDAY, 2, "32.39", id="remote-holiday-30"),
        pytest.param(_SITE, _TIMES.DAY, 2, "32.39", id="on-site-30"),
        pytest.param(_SITE, _TIMES.NIGHT, 2, "38.37", id="on-site-night-54"),
        pytest.param(_SITE, _TIMES.HOLIDAY, 2, "39.87", id="on-site-holiday-60"),
    ],
)
def test_the_work_apart_from_the_normal_hours(
    kind: SeparateWorkKind, time: SeparateWorkTime, hours: int, amount: str
) -> None:
    """The hour with its premium, the detached one with the hours of the minimum."""
    result = _run(SeparateWorkEvent(_DAY, Decimal(hours), kind, time))

    assert _paid(result) == Decimal(amount)


def test_a_detached_overtime_on_a_holiday_has_no_rate_of_its_own() -> None:
    """The table gives it by day and at night alone."""
    event = SeparateWorkEvent(_DAY, Decimal(2), _DETACHED, _TIMES.HOLIDAY)

    with pytest.raises(MissingRuleError, match="detached_overtime"):
        _run(event)


@pytest.mark.parametrize(
    ("kind", "hours", "amount"),
    [
        pytest.param(StandbyKind.HOURS, 16, "13.95", id="workday-7"),
        pytest.param(StandbyKind.HOLIDAY_HOURS, 24, "29.90", id="holiday-10"),
    ],
)
def test_the_hours_of_standby(kind: StandbyKind, hours: int, amount: str) -> None:
    """7% and 10% of 12.4584 for each hour."""
    assert _paid(_run(StandbyEvent(_DAY, kind, Decimal(hours)))) == Decimal(amount)


def test_the_calls_and_the_standby_stay_out_of_the_tfr() -> None:
    """145.43 of an idle month, less the 0.50% of 32.39 and of 13.95."""
    call = SeparateWorkEvent(_DAY, Decimal(2), _SITE)
    standby = StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(16))

    assert [_tfr(_run()), _tfr(_run(call)), _tfr(_run(standby))] == [
        Decimal("145.43"),
        Decimal("145.27"),
        Decimal("145.36"),
    ]


@pytest.mark.parametrize(
    ("event", "tfr"),
    [
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            "147.08",
            id="shift",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
            ),
            "147.57",
            id="sunday-with-rest",
        ),
        pytest.param(
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            "149.22",
            id="sunday",
        ),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.WEEKDAY),
            "145.10",
            id="occasional-overtime",
        ),
    ],
)
def test_the_premiums_in_the_tfr(event: WorkEvent, tfr: str) -> None:
    """The whole pay of the year, what is occasional left to art. 2120 c.c.

    The Sunday with a compensatory rest always counts (art. 115, p. 174):
    145.43 and 30.90 / 13.5 less 0.50%.
    """
    assert _tfr(_run(event)) == Decimal(tfr)
