"""Pubblici esercizi: the stabilimenti balneari and the alberghi diurni.

CCNL of 8 February 2018, special parts (PDF pp. 165-176).  Level 4 in June
2026: 1,692.69 a month (accordo integrativo of 26 June 2024, art. 161).

- Art. 245 c. 1 (p. 166): "quarantaquattro ore per il personale non
  impiegatizio"; art. 160 (p. 116): "190 per il personale con orario normale
  di quarantaquattro ore settimanali; 172 per [...] quaranta ore".  An hour
  of an operaio of the balneari is 1,692.69 / 190 = 8.90889, of an impiegato
  and in the alberghi diurni 1,692.69 / 172 = 9.84122.
- Arts. 246 and 263 (pp. 167, 175): overtime "maggiorata del 30 per cento se
  diurno e del 60 per cento se notturno".  Ten hours by day: 115.82 over
  190, 127.94 over 172; two by night: 28.51 over 190, 31.49 over 172.
- Arts. 247 and 264 (pp. 167, 175): on a festività "oltre alla normale
  retribuzione, quella per le ore di servizi effettivamente prestate, con la
  maggiorazione del 20 per cento".  Eight hours on 2 June: 71.27 and 14.25
  over 190, 78.73 and 15.75 over 172.
- Art. 261 (p. 174): night hours "maggiorata del 25 per cento".  Six hours:
  9.84122 x 6 x 25% = 14.76.
- Art. 249 (p. 167): "Resta confermata l'applicazione della riduzione
  prevista dall'articolo 162" for the third and fourth category: level 4 has
  3.36 less (p. 118), 1,689.33; ten overtime hours of an operaio 1,689.33 /
  190 x 13 = 115.59.
- Art. 240 c. 3 (p. 165): "La disciplina di cui all'articolo 95, non si
  applica alla presente parte speciale": no seasonal supplement in the
  balneari.  Art. 254 (p. 173) has no such clause: the alberghi diurni pay
  20% on a one-month term, 338.54.  Neither part leaves out art. 127: the
  overtime a seasonal worker rests pays nothing in the month.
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "pubblici-esercizi-fipe-angem"
_SEASIDE = "stabilimenti_balneari"
_LOW = "stabilimenti_balneari_terza_quarta_categoria"
_DAY_HOTEL = "alberghi_diurni"
_DAY = date(2026, 6, 10)
_ONE_MONTH = FixedTerm(
    renewals=0,
    naspi_exclusion=NaspiExclusion.SEASONAL,
    term_ends_on=date(2026, 6, 30),
)


def _june(
    subsector: str,
    *events: WorkEvent,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    contract: Permanent | FixedTerm | None = None,
    rate: str | None = None,
) -> PeriodResult:
    hired = date(2025, 1, 1) if contract is None else date(2026, 6, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                category=category,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=subsector,
                options={"seasonal_business": "seasonal"},
                seasonal_rate=None if rate is None else Decimal(rate),
            ),
            facts=PeriodFacts(events=events),
        )
    )


def _posted(result: PeriodResult) -> list[Decimal]:
    return [
        e.amount
        for e in sorted(result.ledger_entries, key=lambda e: e.entry_id)
        if e.entry_id.startswith("cash_2026-06-regular_evt0")
    ]


def _overtime(hours: int, kind: OvertimeKind = OvertimeKind.WEEKDAY) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(hours), kind=kind)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "category", "event", "amounts"),
    [
        (_SEASIDE, WorkerCategory.OPERAIO, _overtime(10), ["115.82"]),
        (
            _SEASIDE,
            WorkerCategory.OPERAIO,
            _overtime(2, OvertimeKind.NIGHT),
            ["28.51"],
        ),
        (_SEASIDE, WorkerCategory.IMPIEGATO, _overtime(10), ["127.94"]),
        (_LOW, WorkerCategory.OPERAIO, _overtime(10), ["115.59"]),
        (_DAY_HOTEL, WorkerCategory.OPERAIO, _overtime(10), ["127.94"]),
        (
            _DAY_HOTEL,
            WorkerCategory.OPERAIO,
            _overtime(2, OvertimeKind.NIGHT),
            ["31.49"],
        ),
        (
            _SEASIDE,
            WorkerCategory.OPERAIO,
            HolidayWorkEvent(event_date=date(2026, 6, 2), hours=Decimal(8)),
            ["14.25", "71.27"],
        ),
        (
            _DAY_HOTEL,
            WorkerCategory.OPERAIO,
            HolidayWorkEvent(event_date=date(2026, 6, 2), hours=Decimal(8)),
            ["15.75", "78.73"],
        ),
        (
            _DAY_HOTEL,
            WorkerCategory.OPERAIO,
            NightShiftEvent(event_date=_DAY, hours=Decimal(6)),
            ["14.76"],
        ),
    ],
    ids=[
        "seaside-day",
        "seaside-night",
        "seaside-impiegato",
        "seaside-low-category",
        "day-hotel-day",
        "day-hotel-night",
        "seaside-holiday",
        "day-hotel-holiday",
        "day-hotel-night-work",
    ],
)
def test_the_supplements_of_the_special_parts(
    subsector: str, category: WorkerCategory, event: WorkEvent, amounts: list[str]
) -> None:
    """Arts. 246-247 and 261-264 on the hour of the sub-sector and category."""
    paid = _posted(_june(subsector, event, category=category))

    assert paid == [Decimal(a) for a in amounts]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "base"),
    [(_SEASIDE, "1692.69"), (_LOW, "1689.33")],
    ids=["first-second", "third-fourth"],
)
def test_the_low_categories_have_the_reduced_pay(subsector: str, base: str) -> None:
    """Arts. 162 and 249: 3.36 less at level 4."""
    (item,) = (i for i in _june(subsector).pay_items if i.kind == "base_salary_earning")

    assert item.amount == Decimal(base)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_low_categories_take_the_table_of_the_aziende_minori() -> None:
    """Art. 162 gives one reduction to both, at every level and date."""
    for level in load_ccnl(_CCNL).levels:
        tables = level.base_salary_by_subsector
        assert tables[_LOW] == tables["aziende_minori"]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_low_categories_keep_the_rules_of_the_balneari() -> None:
    """The same sickness, divisor and 76 hours of permits."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.subsector_rules[_LOW] == work.subsector_rules[_SEASIDE]
    named = [
        h.subsectors
        for p in work.leave_rules.permits
        for h in p.annual_hours
        if h.subsectors
    ]
    assert named == [(_SEASIDE, _LOW)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "rate", "expected"),
    [
        (_SEASIDE, None, []),
        (_SEASIDE, "0.25", []),
        (_LOW, None, []),
        (_DAY_HOTEL, None, ["338.54"]),
    ],
    ids=["seaside", "seaside-stated-rate", "seaside-low-category", "day-hotel"],
)
def test_the_balneari_have_no_seasonal_supplement(
    subsector: str, rate: str | None, expected: list[str]
) -> None:
    """Art. 240 c. 3 leaves out art. 95 whole; the alberghi diurni keep it."""
    paid = [
        i.amount
        for i in _june(subsector, contract=_ONE_MONTH, rate=rate).pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]

    assert paid == [Decimal(e) for e in expected]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize("subsector", [_SEASIDE, _DAY_HOTEL])
def test_the_seasonal_overtime_may_be_rested(subsector: str) -> None:
    """Art. 127 holds in both special parts: EUR 0 in the month."""
    rested = OvertimeEvent(_DAY, Decimal(10), banked=True)

    assert sum(_posted(_june(subsector, rested, contract=_ONE_MONTH))) == 0
