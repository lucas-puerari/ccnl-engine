"""The INAIL daily base on the contractual week of ten CCNLs.

- Anaste (2026, PDF e02bac8a5fd3), art. 38 (p. 44): 38 hours; over 164 (p. 63).
- Cooperative sociali (2025, PDF 3ed1d0909895), art. 51 (p. 90): 38; "165 per
  un orario contrattuale di lavoro di 38 ore settimanali" (p. 106).
- Elettrico (2025, PDF ed6009cfc644), art. 27 (p. 85): 38, and 40 for the
  turnisti (p. 87); 168.60 "a tutti gli effetti" (p. 125).
- Logistica (2025, PDF 99d743d09249), arts. 9 and 11 (pp. 27, 30): 39; over
  168 (p. 86).
- Poste (2024, PDF 84ca233b59d1), art. 29 (p. 80): 36; over 156 (p. 141).
- Allevatori (2023, PDF 9735471887e7), art. 11 (p. 25): 38; over "il numero
  medio di ore di lavoro" (p. 31), 164.67.
- RSA AIOP (2026, PDF 67225dad1b07), art. 11 (p. 8): 38; over 165 (p. 37).
- UNEBA (2026, PDF 5d70e03494dc), art. 50 (p. 57): 38; over 164 (p. 52).
- AIOP-ARIS (2020, PDF 183c5c0a01c9), art. 18 (p. 19): 36 hours from A to DS3
  but D4, 38 for the others; art. 58 (p. 88): the month over 26, then "per 6,
  ovvero per 6,33 per coloro che effettuano l'orario di lavoro di 38 ore".

Injury of Wednesday 4 March, recovered on the 13th; no full-time week stated.
After the day of the injury and three waiting days, INAIL pays six calendar
days at 60%: month / divisor x week / 6 x 0.60 x 6 x (12 + n) / 12,
where n is the CCNL's extra months (13th and, where due, 14th).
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
from italian_payroll_engine.events import OvertimeEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

_HIRED = date(2024, 1, 1)
_ELETTRICO = "elettrico-elettricita-futura"
_AIOP_ARIS = "sanita-privata-aiop-aris"


def _run(
    ccnl_id: str,
    level: str,
    *events: WorkInjuryEvent | OvertimeEvent,
    year: int = 2026,
    week: int | None = None,
    category: WorkerCategory | None = None,
) -> PeriodResult:
    """Run March of ``year``.

    Returns:
        The result.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                full_time_weekly_hours=None
                if week is None
                else WeeklyHours(Decimal(week)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


def _inail(
    ccnl_id: str,
    level: str,
    year: int = 2026,
    week: int | None = None,
    category: WorkerCategory | None = None,
) -> Decimal:
    """Return the INAIL indemnity of the injury of 4 March.

    Returns:
        The indemnity of the six days.
    """
    event = WorkInjuryEvent(date(year, 3, 4), date(year, 3, 13))
    result = _run(ccnl_id, level, event, year=year, week=week, category=category)
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return Decimal(str(decision.inputs["indemnity"]))


def _overtime(ccnl_id: str, level: str, week: int | None = None) -> Decimal:
    """Return the pay of an hour of overtime on a weekday.

    Returns:
        The gross the hour adds to the month.
    """
    worked = _run(
        ccnl_id, level, OvertimeEvent(date(2026, 3, 17), Decimal(1)), week=week
    )
    return worked.period_gross - _run(ccnl_id, level, week=week).period_gross


@pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")
def test_anaste() -> None:
    """Level 4: 1,562.10 / 164 x 38 x 0.60 x 13 / 12 = 235.27."""
    ccnl_id = "istituzioni-servizi-socio-assistenziali-anaste"
    assert _inail(ccnl_id, "4") == Decimal("235.27")


@pytest.mark.census("cooperative-sociali")
def test_cooperative_sociali() -> None:
    """C1 with a scatto: 1,563.80 / 165 x 38 x 0.60 x 13.5 / 12 = 243.10."""
    assert _inail("cooperative-sociali", "C1") == Decimal("243.10")


@pytest.mark.census("elettrico-elettricita-futura")
def test_elettrico() -> None:
    """BS: 2,584.73 / 168.60 x 38 x 0.60 x 14 / 12 = 407.79."""
    assert _inail(_ELETTRICO, "BS") == Decimal("407.79")


@pytest.mark.census("elettrico-elettricita-futura")
def test_elettrico_shift_week() -> None:
    """A turnista states 40 hours, the hour is unchanged.

    2,584.70 / 168.60 x 40 x 0.60 x 14 / 12 = 429.25.
    """
    assert _inail(_ELETTRICO, "BS", week=40) == Decimal("429.25")
    hour = _overtime(_ELETTRICO, "BS")
    assert hour == _overtime(_ELETTRICO, "BS", week=40) == Decimal("22.90")


@pytest.mark.census("logistica-trasporto-confetra")
def test_logistica() -> None:
    """Level 4: 1,873.46 / 168 x 39 x 0.60 = 260.95 (40: 267.64)."""
    assert _inail("logistica-trasporto-confetra", "4") == Decimal("260.95")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_logistica_travelling() -> None:
    """C3: 2,046.41 / 168 x 39 x 0.60 = 285.03 (40: 292.34)."""
    ccnl_id = "logistica-trasporto-confetra-viaggiante"
    paid = _inail(ccnl_id, "C3", category=WorkerCategory.OPERAIO)
    assert paid == Decimal("285.03")


@pytest.mark.census("poste-italiane-k700")
def test_poste() -> None:
    """C: 1,906.42 / 156 x 36 x 0.60 x 14 / 12 = 307.96."""
    assert _inail("poste-italiane-k700", "C") == Decimal("307.96")


@pytest.mark.census("organizzazioni-allevatori-aia")
def test_allevatori() -> None:
    """Level 2/3: 1,936.71 / 164.67 x 38 x 0.60 x 14 / 12 = 312.85."""
    assert _inail("organizzazioni-allevatori-aia", "2/3") == Decimal("312.85")


@pytest.mark.census("rsa-aiop")
def test_rsa_aiop() -> None:
    """C in 2027: 1,533.38 / 165 x 38 x 0.60 x 13 / 12 = 229.54.

    In March 2026 the divisor is still 173, of 40 hours: 1,419.80 / 173 x 40
    x 0.60 x 13 / 12 = 213.38.
    """
    assert _inail("rsa-aiop", "C", year=2027) == Decimal("229.54")
    assert _inail("rsa-aiop", "C") == Decimal("213.38")


@pytest.mark.census("uneba-uneba")
def test_uneba() -> None:
    """Level 4: 1,493.89 / 164 x 38 x 0.60 x 14 / 12 = 242.30."""
    assert _inail("uneba-uneba", "4") == Decimal("242.30")


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_36_hours() -> None:
    """B: 1,579.86 / 156 x 36 x 0.60 x 13 / 12 = 236.98; the hour x 1.20 = 12.15.

    Who states 38 hours divides by 164.58: 1,579.86 / 164.58 x 1.20 = 11.52.
    Another week, which the text does not have, keeps 156.
    """
    assert _inail(_AIOP_ARIS, "B") == Decimal("236.98")
    hours = [_overtime(_AIOP_ARIS, "B", week) for week in (None, 36, 40, 38)]
    assert hours == [Decimal("12.15")] * 3 + [Decimal("11.52")]


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_38_hours() -> None:
    """E: 2,410.22 / 164.58 x 38 x 0.60 x 13 / 12 = 361.72; the hour x 1.20 = 17.57.

    Over 156 the hour was 18.54, still that of who states 36 hours.  D4 has
    38 hours, DS3 above it 36: 2,209.98 and 2,345.38 a month.
    """
    assert _inail(_AIOP_ARIS, "E") == Decimal("361.72")
    hours = [_overtime(_AIOP_ARIS, "E", week) for week in (None, 38, 36)]
    assert hours == [Decimal("17.57"), Decimal("17.57"), Decimal("18.54")]
    assert _overtime(_AIOP_ARIS, "D4") == Decimal("16.11")
    assert _overtime(_AIOP_ARIS, "DS3") == Decimal("18.04")
