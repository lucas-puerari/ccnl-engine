"""Edilizia ANCE impiegati: the pay of the apprentices, May 2026.

Art. 92, coordinated text of 2025 (PDF 22363708bbe4, pp. 83-88): shares of
"stipendio mensile, ex indennità di contingenza, [...] premio di produzione per
gli impiegati, EDR, eventuale elemento variabile".

- professionalizzante, on the level aimed at: 72, 72, 78, 78, 85 and 90% by
  semester; with an earlier apprenticeship the pay starts at "quella relativa
  al semestre nel quale il precedente periodo è stato interrotto";
- first level, on level 2 for a diploma and level 1 for the rest: 65 to 90%;
- alta formazione, on the level held: 70, 70, 78, 78, 85 and 90%;
- the last two pay 10% for the training in the firm and nothing at school: 40
  hours of school, 20 of training and 100 of work are (100 + 2) / 160 = 0.6375
  of the share.

A sick apprentice is owed "la differenza tra il trattamento economico a carico
dell'INPS e quello previsto per gli impiegati all'art. 66": the whole pay.
Full pay is 1,117.36 + 512.87 + 10.33 at level 1, 1,307.31 + 516.43 + 10.33 at
level 2 and 1,676.02 + 523.35 + 10.33 at level 5.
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
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.events import SicknessEpisode, WorkEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_HIRED = date(2025, 3, 1)
_HOURS = DualHours(Decimal(40), Decimal(20), Decimal(100))


def _run(
    contract: Apprentice | Permanent, *events: WorkEvent, province: str | None = None
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code="5",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events, work_province=province, presence_days=20),
            opening_state=fresh_tax_year(2026),
        )
    )


@pytest.mark.parametrize(
    ("months", "gross"),
    [
        pytest.param(0, "1590.98", id="first"),
        pytest.param(6, "1590.98", id="second"),
        pytest.param(12, "1723.57", id="third"),
        pytest.param(18, "1723.57", id="fourth"),
        pytest.param(24, "1878.25", id="fifth"),
        pytest.param(30, "1988.74", id="sixth"),
    ],
)
def test_the_professional_apprentice_by_semester(months: int, gross: str) -> None:
    """72, 72, 78, 78, 85 and 90% of 2,209.70, each element to the cent.

    ``months`` counts those of an earlier apprenticeship: the pay starts at
    the semester it stopped in.
    """
    assert _run(Apprentice(months, track="standard")).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("track", "months", "gross"),
    [
        pytest.param("diploma_ifts", 0, "760.00", id="diploma-first"),
        pytest.param("diploma_ifts", 12, "876.92", id="diploma-third"),
        pytest.param("diploma_ifts", 36, "1052.30", id="diploma-seventh"),
        pytest.param("qualifica_altri", 0, "679.81", id="qualifica-first"),
        pytest.param("qualifica_altri", 30, "941.28", id="qualifica-sixth"),
        pytest.param("alta_formazione_ricerca", 0, "986.07", id="alta-first"),
        pytest.param("alta_formazione_ricerca", 12, "1098.78", id="alta-third"),
        pytest.param("alta_formazione_ricerca", 30, "1267.82", id="alta-sixth"),
    ],
)
def test_the_dual_apprentice(track: str, months: int, gross: str) -> None:
    """The share of the semester by 0.6375 of the pay of the level."""
    third = track.startswith("alta")
    programme = (
        ApprenticeshipProgramme.THIRD_LEVEL
        if third
        else ApprenticeshipProgramme.FIRST_LEVEL
    )
    contract = Apprentice(months, track=track, programme=programme, hours=_HOURS)

    assert _run(contract).period_gross == Decimal(gross)


def test_a_sick_apprentice_keeps_the_whole_pay() -> None:
    """11 to 22 May: the 797.03 taken off come back, INPS and employer."""
    illness = SicknessEpisode("may", date(2026, 5, 11), date(2026, 5, 22))
    result = _run(Apprentice(14, track="standard"), illness)

    assert result.unpaid_absence_deduction == Decimal("797.03")
    assert result.period_gross - Decimal("797.03") == Decimal("1723.57")


@pytest.mark.parametrize(
    ("province", "evr", "mensa"),
    [
        pytest.param("IT-MI", "64.04", "160.78", id="milano"),
        pytest.param("IT-BG", "51.90", "181.00", id="bergamo"),
    ],
)
def test_the_provincial_evr_and_mensa(province: str, evr: str, mensa: str) -> None:
    """Art. 46 and art. 48: the amounts of the table of the Cassa Edile."""
    items = {
        i.item_id.split("_2026")[0]: i.amount
        for i in _run(Permanent(), province=province).pay_items
    }

    assert items["allowance_evr"] == Decimal(evr)
    assert items["allowance_mensa"] == Decimal(mensa)
