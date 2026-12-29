"""Overtime and premiums in the TFR base, by the clause of each CCNL.

The quota is the pay of the month over 13.5 (art. 2120 c. 1 c.c.), September
2026, a worker hired on 1 January 2025; ten nights of eight hours.

Commercio, art. 253 (p. 245): out 'i compensi per lavoro straordinario e per
lavoro festivo'; night and Sunday work are not named.  Level 4 1,781.68, over
168: 10.605238.  Month 131.98; nights 15%: 12.73 x 10, 1,908.98 / 13.5 =
141.41; a Sunday 30%: 25.45, 1,807.13 / 13.5 = 133.86.  The 35% of the
supplementary hours holds the TFR (art. 96); the elastic clauses count in no
other institute (art. 97).

FIPE, art. 217 (PDF p. 148): the TFR of L. 297/1982, so what is not occasional.
Level 4 1,692.69, over 172: 9.841221.  Month 125.38; nights 25%: 19.68 x 10,
1,889.49 / 13.5 = 139.96; ten hours at 1.30: 127.94, 134.86; a holiday at
1.20: 94.48, 132.38.  Art. 79 settles the TFR of the supplementary hours with
its 30%; art. 83 keeps the elastic clauses out.

Logistica, art. 37 c. 2 (p. 54): a pay 'composta tassativamente' of a list
without overtime and premiums.  Level 3S 2,010.37: 148.92; I110 1,737.24:
128.68.

Federmeccanica, Sez. IV Tit. VIII art. 5 (p. 193): out the pay 'oltre il
normale orario'.  C3 2,211.43, over 173: 12.782832.  Month 163.81; nights
30%: 30.68 x 10, 2,518.23 / 13.5 = 186.54; ten supplementary hours at 1.10:
140.61, 174.23.  Eight hours of holiday work at 1.50: 153.39, 175.17; the
hours after them are 'straordinario festivo' and stay out (p. 119-120).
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
    PeriodResult,
)
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

type _Work = NightShiftEvent | OvertimeEvent | HolidayWorkEvent

_HIRED = date(2025, 1, 1)
_DAY = date(2026, 9, 7)
_SUNDAY = date(2026, 9, 6)
_COMMERCIO = ("commercio-confcommercio", "4")
_FIPE = ("pubblici-esercizi-fipe-angem", "4")
_CATERING = ("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "4")
_LOGISTICA = ("logistica-trasporto-confetra", "3S")
_DRIVERS = ("logistica-trasporto-confetra-viaggiante", "I110")
_METAL = ("metalmeccanico-federmeccanica", "C3")


def _nights(*, regular: bool | None = True) -> tuple[_Work, ...]:
    return tuple(
        NightShiftEvent(date(2026, 9, day), hours=Decimal(8), regular=regular)
        for day in (7, 8, 9, 10, 11, 21, 22, 23, 24, 25)
    )


def _overtime(kind: OvertimeKind = OvertimeKind.WEEKDAY) -> tuple[_Work, ...]:
    return (OvertimeEvent(_DAY, Decimal(10), kind=kind, non_occasional=True),)


_HOLIDAY = (HolidayWorkEvent(_DAY, hours=Decimal(8), regular=True),)
_SUNDAY_WORK = (
    HolidayWorkEvent(
        _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY, regular=True
    ),
)


def _run(bundle: tuple[str, str], *events: _Work) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 27),
            employment=Employment(
                ccnl_id=bundle[0],
                level_code=bundle[1],
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _quota(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    quota = decision.inputs["quota"]
    assert isinstance(quota, Decimal)
    return quota


def _notices(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code.startswith("supplement_")]


@pytest.mark.census(
    "commercio-confcommercio",
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
    "metalmeccanico-federmeccanica",
)
@pytest.mark.parametrize(
    ("bundle", "events", "quota"),
    [
        pytest.param(_COMMERCIO, (), "131.98", id="commercio-month"),
        pytest.param(_COMMERCIO, _nights(), "141.41", id="commercio-nights"),
        pytest.param(_COMMERCIO, _SUNDAY_WORK, "133.86", id="commercio-sunday"),
        pytest.param(_COMMERCIO, _HOLIDAY, "131.98", id="commercio-holiday"),
        pytest.param(_COMMERCIO, _overtime(), "131.98", id="commercio-overtime"),
        pytest.param(
            _COMMERCIO,
            _overtime(OvertimeKind.SUPPLEMENTARY),
            "131.98",
            id="commercio-supplementary",
        ),
        pytest.param(
            _COMMERCIO,
            _overtime(OvertimeKind.ELASTIC_INCREASE),
            "131.98",
            id="commercio-elastic-increase",
        ),
        pytest.param(
            _COMMERCIO,
            _overtime(OvertimeKind.ELASTIC_PLACEMENT),
            "131.98",
            id="commercio-elastic-placement",
        ),
        pytest.param(_FIPE, (), "125.38", id="fipe-month"),
        pytest.param(_FIPE, _nights(), "139.96", id="fipe-nights"),
        pytest.param(_FIPE, _overtime(), "134.86", id="fipe-overtime"),
        pytest.param(_FIPE, _HOLIDAY, "132.38", id="fipe-holiday"),
        pytest.param(
            _FIPE,
            _overtime(OvertimeKind.SUPPLEMENTARY),
            "125.38",
            id="fipe-supplementary",
        ),
        pytest.param(
            _FIPE,
            _overtime(OvertimeKind.ELASTIC_INCREASE),
            "125.38",
            id="fipe-elastic-increase",
        ),
        pytest.param(
            _FIPE,
            _overtime(OvertimeKind.ELASTIC_PLACEMENT),
            "125.38",
            id="fipe-elastic-placement",
        ),
        pytest.param(_CATERING, _nights(), "139.96", id="catering-nights"),
        pytest.param(_CATERING, _overtime(), "134.86", id="catering-overtime"),
        pytest.param(
            _CATERING,
            _overtime(OvertimeKind.SUPPLEMENTARY),
            "125.38",
            id="catering-supplementary",
        ),
        pytest.param(_LOGISTICA, _nights(), "148.92", id="logistica-nights"),
        pytest.param(_LOGISTICA, _overtime(), "148.92", id="logistica-overtime"),
        pytest.param(_LOGISTICA, _HOLIDAY, "148.92", id="logistica-holiday"),
        pytest.param(_DRIVERS, _overtime(), "128.68", id="drivers-overtime"),
        pytest.param(_DRIVERS, _HOLIDAY, "128.68", id="drivers-holiday"),
        pytest.param(_METAL, (), "163.81", id="metal-month"),
        pytest.param(_METAL, _nights(), "186.54", id="metal-nights"),
        pytest.param(_METAL, _overtime(), "163.81", id="metal-overtime"),
        pytest.param(_METAL, _HOLIDAY, "175.17", id="metal-holiday"),
        pytest.param(
            _METAL,
            _overtime(OvertimeKind.HOLIDAY),
            "163.81",
            id="metal-holiday-overtime",
        ),
        pytest.param(
            _METAL,
            (*_HOLIDAY, *_overtime(OvertimeKind.HOLIDAY)),
            "175.17",
            id="metal-holiday-and-overtime",
        ),
        pytest.param(
            _METAL,
            _overtime(OvertimeKind.SUPPLEMENTARY),
            "174.23",
            id="metal-supplementary",
        ),
    ],
)
def test_the_clause_sets_the_base(
    bundle: tuple[str, str], events: tuple[_Work, ...], quota: str
) -> None:
    """Regular work, in or out as the clause says, and no notice."""
    result = _run(bundle, *events)
    assert _quota(result) == Decimal(quota)
    assert not _notices(result)


@pytest.mark.census(
    "commercio-confcommercio",
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
    "metalmeccanico-federmeccanica",
)
@pytest.mark.parametrize(
    ("bundle", "quota", "notices"),
    [
        pytest.param(_COMMERCIO, "131.98", 1, id="commercio"),
        pytest.param(_FIPE, "125.38", 1, id="fipe"),
        pytest.param(_CATERING, "125.38", 1, id="catering"),
        pytest.param(_LOGISTICA, "148.92", 0, id="logistica"),
        pytest.param(_METAL, "163.81", 1, id="metal"),
    ],
)
def test_nights_not_stated_as_regular_stay_out(
    bundle: tuple[str, str], quota: str, notices: int
) -> None:
    """With a notice where the law decides, without where the clause does."""
    result = _run(bundle, *_nights(regular=None))
    assert _quota(result) == Decimal(quota)
    assert _notices(result) == ["supplement_regularity_unstated"] * notices
