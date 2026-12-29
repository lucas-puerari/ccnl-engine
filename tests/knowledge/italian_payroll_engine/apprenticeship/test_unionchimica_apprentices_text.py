"""Chimica affini PMI, the apprentice (renewal of 26 July 2016, PDF pp. 3-4).

"l'inquadramento del lavoratore non potrà essere inferiore di più di due livelli";
"Fino al compimento dei primi dieci mesi [...] la retribuzione pari al minimo
tabellare del livello di inquadramento iniziale.  Decorsi i primi dieci mesi [...]
del livello di inquadramento immediatamente successivo".  The minimi of 2026: A
1,690.69, B 1,830.43, C 2,033.35, D 2,267.00, F 2,703.06, G 2,973.58, H 3,168.51.

"La durata delle ferie è di 4 settimane": 20 days of five a week.

"Il periodo di apprendistato non è considerato utile per la maturazione degli
istituti contrattuali che fanno riferimento all'anzianità di servizio": no scatto
after 30 months of it, and the two years of the first, 13.94 at D, start with the
qualification.

"Agli apprendisti assenti per malattia [...] l'azienda riconoscerà [...] lo stesso
trattamento a proprio carico spettante ai lavoratori non apprendisti di pari
qualifica ed alle stesse condizioni": the rates of art. 45 on the pay of the
apprentice.  Ill from Monday 7 to Friday 18 September 2026, eleven days from Monday
to Saturday, INPS at 50% from the fourth.  Paid as B, 1,830.43 / 25 = 73.2172 a day:

- after the probation the three waiting days, 219.65, and the other half of the
  eight, 292.87: with INPS 805.39, what he earns at work;
- in the probation nothing, as for the others.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, ccnl="chimica-affini-pmi-unionchimica", level="D")
_HIRED = {5: date(2026, 4, 1), 9: date(2025, 12, 1), 10: date(2025, 11, 1)}
_HIRED[30] = date(2024, 3, 1)
_ILL = SicknessEpisode(
    "september",
    date(2026, 9, 7),
    date(2026, 9, 18),
    has_dependants=True,
    hospital_stays=(),
)


def _apprentice(months: int, track: str = "professionalizzante_C_H") -> Apprentice:
    return Apprentice(months, track, training_ends_on=date(2029, 3, 31))


def _month(level: str, months: int, track: str, category: WorkerCategory) -> Decimal:
    result = run(
        9,
        level=level,
        category=category,
        apprentice=_apprentice(months, f"professionalizzante_{track}"),
        hired=_HIRED[months],
    )
    return paid(result, "base_salary_2026-09-regular")


@pytest.mark.parametrize(
    ("level", "months", "track", "category", "minimo"),
    [
        ("H", 9, "C_H", WorkerCategory.QUADRO, "2703.06"),
        ("H", 10, "C_H", WorkerCategory.QUADRO, "2973.58"),
        ("D", 9, "C_H", OPERAIO, "1830.43"),
        ("D", 10, "C_H", OPERAIO, "2033.35"),
        ("C", 9, "C_H", IMPIEGATO, "1690.69"),
        ("C", 10, "C_H", IMPIEGATO, "1830.43"),
        ("B", 9, "B", OPERAIO, "1690.69"),
        ("B", 30, "B", OPERAIO, "1690.69"),
        ("A", 9, "A", OPERAIO, "1690.69"),
    ],
    ids=["h-9", "h-10", "d-9", "d-10", "c-9", "c-10", "b-9", "b-30", "a-9"],
)
def test_the_two_steps(
    level: str, months: int, track: str, category: WorkerCategory, minimo: str
) -> None:
    """Two levels below for ten months, then one; none is below A."""
    assert _month(level, months, track, category) == Decimal(minimo)


def test_four_weeks_of_ferie() -> None:
    """A month matures a twelfth of 20 days."""
    result = run(9, apprentice=_apprentice(5), hired=_HIRED[5])
    (ferie,) = (
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    )

    assert ferie == 20


def test_the_training_is_no_seniority() -> None:
    """None during it, and the first scatto two years after it."""

    def scatti(since: date, apprentice: Apprentice | None = None) -> Decimal:
        fact = SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS)
        month = run(9, apprentice=apprentice, hired=_HIRED[30], seniority=fact)
        return paid(month, "seniority_2026-09-regular")

    assert scatti(_HIRED[30], _apprentice(30)) == 0
    assert scatti(date(2026, 9, 1)) == 0
    assert scatti(date(2024, 9, 1)) == Decimal("13.94")


@pytest.mark.parametrize(
    ("probation_until", "waiting", "half"),
    [(date(2026, 5, 31), "219.65", "292.87"), (date(2026, 9, 30), "0", "0")],
    ids=["after-the-probation", "in-the-probation"],
)
def test_the_sickness_of_an_apprentice(
    probation_until: date, waiting: str, half: str
) -> None:
    """The rates of the others on the pay of the training, INPS beside them."""

    def ill(apprentice: Apprentice | None) -> PeriodResult:
        return run(
            9,
            _ILL,
            apprentice=apprentice,
            hired=_HIRED[5],
            probation_until=probation_until,
        )

    apprentice = ill(_apprentice(5))
    assert paid(apprentice, "_crnz") == Decimal(waiting)
    assert paid(apprentice, "_intg") == Decimal(half)
    assert paid(apprentice, "_inps") == Decimal("292.87")
    assert bool(paid(ill(None), "_crnz")) is bool(Decimal(waiting))
