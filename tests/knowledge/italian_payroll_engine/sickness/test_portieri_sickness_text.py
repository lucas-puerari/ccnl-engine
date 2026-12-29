"""Proprietari di fabbricati, the sickness of arts. 105-108 (30 October 2025).

Art. 106 c. 1, PDF p. 67: "una indennità giornaliera (con esclusione della
giornata di riposo settimanale)", 65% "fino al 20° giorno [...] con un minimo di
€ 28,00", 75% "dal 21° giorno [...] con un minimo di € 31,00"; "decorrerà dal
3° giorno di malattia"; "il periodo di carenza sarà indennizzato per le
malattie di durata superiore a 8 giorni".  C. 5, p. 68: for the new hires "dal
1° giorno successivo al terzo mese dell'assunzione".  Art. 108, p. 69: for
profiles A, C and D; profiles B "già fruiscono dell'indennità economica di
malattia da parte dell'Istituto competente per legge".

March 2026, ill from Monday 2; days Monday to Saturday over 26.

- A3, 1,379.32: 53.0508 a day, 34.4830 at 65% and 39.7881 at 75%.
  Three days: the third alone, 34.48; five: three, 103.45; eight: five
  (Sunday out), 172.41; nine: all eight, 275.86; twenty-five to the 26th:
  seventeen at 65% and five at 75%, 586.21 + 193.63 = 779.84 with
  day 21 on Sunday 22.
- Five days of a clerk, by item on the running total: C4 1,512.61 + 26.66, day 3
  58.18 + 1.03 and days 4-5 116.36 + 2.05, at 65% 38.49 + 76.97 = 115.46; D1
  1,439.90 + 20.00, 56.15 and 112.30, 36.50 + 73.00 = 109.50.
- A1 hired on 1 March, 1,240.42: nothing; the first paid day is 1 June.
- A3 hired on 10 December 2025, 1,359.32, ill from 2 to 20 March: paid from
  the 10th, ten days, 33.9830 each: 339.83.
- B4: the employer adds nothing.  INPS, 1,370.02 / 26 = 52.6931 a day at 50%:
  days 4 and 5 of five, 52.69.

The minimums: the lowest pay of the tables, A1 1,240.42, gives 31.01 at 65%
and 35.78 at 75%, above 28 and 31.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_ID = "portieri-fabbricati-confedilizia"
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_MONDAY = date(2026, 3, 2)
_EXTENDED = date(2026, 4, 27)


def _sick(
    level: str,
    days: int,
    first: date = _MONDAY,
    category: WorkerCategory = _OPERAIO,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    episode = SicknessEpisode("s", first, first + timedelta(days=days - 1))
    return commercio_run(
        episode, ccnl_id=_ID, level_code=level, category=category, **worker
    )


def _paid(result: PeriodResult, *kinds: str) -> Decimal:
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.endswith(tuple(f"_evt0_{kind}" for kind in kinds))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("days", "paid"),
    [
        (2, "0"),
        (3, "34.48"),
        (5, "103.45"),
        (8, "172.41"),
        (9, "275.86"),
        (25, "779.84"),
    ],
)
def test_the_employer_pays_a_porter(days: int, paid: str) -> None:
    """65% and 75%, the first two days from an illness of nine; no INPS."""
    result = _sick("A3", days)
    assert _paid(result, "crnz", "intg") == Decimal(paid)
    assert _paid(result, "inps") == 0


@pytest.mark.parametrize(
    ("level", "category", "paid"),
    [("C4", _IMPIEGATO, "115.46"), ("D1", _OPERAIO, "109.50")],
)
def test_the_clerks_and_profile_d_have_the_same(
    level: str, category: WorkerCategory, paid: str
) -> None:
    """Three days at 65% of 1,539.27 and 1,459.90 over 26."""
    result = _sick(level, 5, category=category)
    assert _paid(result, "crnz", "intg") == Decimal(paid)
    assert _paid(result, "inps") == 0


def test_nothing_in_the_first_three_months() -> None:
    """Art. 106 c. 5: an illness under way is paid from the day after them."""
    march = EmploymentPeriod(date(2026, 3, 1))
    assert not _paid(
        _sick("A1", 9, date(2026, 3, 16), employment_period=march), "crnz", "intg"
    )
    december = EmploymentPeriod(date(2025, 12, 10))
    result = _sick("A3", 19, employment_period=december)
    assert _paid(result, "crnz", "intg") == Decimal("339.83")


@pytest.mark.parametrize("days", [3, 5])
def test_the_cleaners_have_the_inps_indemnity_alone(days: int) -> None:
    """Art. 108 c. 2: the employer owes them nothing of its own."""
    result = _sick("B4", days)
    assert _paid(result, "crnz", "intg") == 0
    assert _paid(result, "inps") == (Decimal("52.69") if days == 5 else 0)


def test_an_apprentice_keeps_the_cover_of_the_law() -> None:
    """L. 296/2006 art. 1 c. 773: INPS pays days 4 and 5, the employer to 65%.

    90% of 1,439.90 is 1,295.91, 49.84 a day: day 3 32.40, INPS 49.84 and
    15% on top, 14.95.
    """
    apprentice = Apprentice(20, "professionalizzante_24")
    result = _sick("D1", 5, contract_type=apprentice)
    assert _paid(result, "inps") == Decimal("49.84")
    assert _paid(result, "crnz", "intg") == Decimal("47.35")


def test_no_table_reaches_the_minimums() -> None:
    """The lowest pay of the porters and clerks is above 28 and 31 a day."""
    lowest = min(
        present(period.value)
        for level in load_ccnl(_ID).levels
        for period in level.base_salary.periods
        if not level.code.startswith("B")
    )
    assert lowest == Decimal("1240.42")
    assert lowest * Decimal("0.65") / 26 > 28
    assert lowest * Decimal("0.75") / 26 > 31


def _run(month: int, until: date, opening: PeriodState) -> PeriodResult:
    hired = date(2018, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="A3",
                category=_OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(3)),
            facts=PeriodFacts(events=(SicknessEpisode("s", _EXTENDED, until),)),
            opening_state=opening,
        )
    )


def test_a_certificate_extended_in_the_next_month() -> None:
    """Ill from 27 April to 6 May: May adds the first two days, 2 x 34.48.

    April knew four days and paid the third and the fourth; the third is not
    paid again.
    """
    april = _run(4, date(2026, 4, 30), PeriodState.zero())
    may = _run(5, date(2026, 5, 6), april.closing_state)
    assert _paid(april, "crnz", "intg") == Decimal("68.97")
    assert _paid(may, "crnz_extension") == Decimal("68.97")
