"""Chimica affini PMI, the injury of an apprentice (26 July 2016, p. 4).

"Nel caso di infortunio sul lavoro o malattia professionale l'azienda integrerà la
retribuzione in modo tale da raggiungere il trattamento complessivo netto spettante
ad un lavoratore non apprendista di pari qualifica, in aggiunta al trattamento a
carico dell'Istituto assicuratore (INAIL)": the net of a worker of the level the
training leads to, his INAIL indemnity included.

Injury of Monday 7 September 2026, up to Sunday 20: three waiting days, 8-10, and
eight paid days, INAIL for ten.  A worker contributes 9.49%, an apprentice 6.14%.
INAIL pays 60% of the monthly pay / 175 x 40 / 6 x 13 / 12 a day.

- Qualified worker of level D, 2,267.00, 90.68 a day: 272.04 of waiting days; 725.44
  less 561.35 of INAIL, 164.09 of the firm.  Net: 246.22 and 709.87.
- Apprentice paid as level B, 1,830.43: INAIL pays him 453.25.  Waiting days 246.22 /
  0.9386 = 262.33; the others (709.87 - 453.25) / 0.9386 = 273.40.
- Paid as level C after ten months, 2,033.35, INAIL 503.50: 262.33 and 219.87.  The
  training is no seniority: two years and a half of it add no increment.
- Level A trains at its own pay, 1,690.69: 202.88, and 541.02 less 418.65, 122.37.
  He nets more than the qualified worker already, and keeps it.

A longer injury, paid as level C:

- 11 May 2026, the whole September at 75%: the firm owes a D nothing, INAIL pays
  2,105.07 to him and 1,888.11 to the apprentice: 216.96 / 0.9386 = 231.15.
- 2 March 2026: the treatment ends on 28 December, the 301st day after; January 2027
  has nothing.

The TFR stays on the pay of the training: 1,830.43 / 13.5 = 135.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", category=WorkerCategory.OPERAIO
)
_SEPTEMBER = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 20))


def _apprentice(months: int, track: str = "professionalizzante_C_H") -> Apprentice:
    return Apprentice(months, track, training_ends_on=date(2029, 3, 31))


@pytest.mark.parametrize(
    ("level", "apprentice", "hired", "waiting", "top_up"),
    [
        ("D", None, date(2026, 4, 1), "272.04", "164.09"),
        ("D", _apprentice(5), date(2026, 4, 1), "262.33", "273.40"),
        ("D", _apprentice(30), date(2024, 3, 1), "262.33", "219.87"),
        (
            "A",
            _apprentice(5, "professionalizzante_A"),
            date(2026, 4, 1),
            "202.88",
            "122.37",
        ),
    ],
    ids=["qualified", "paid-as-b", "paid-as-c", "level-a"],
)
def test_the_firm_reaches_the_net_of_the_qualified_worker(
    level: str, apprentice: Apprentice | None, hired: date, waiting: str, top_up: str
) -> None:
    """The waiting days and the others, on the payslip of September."""
    month = run(9, _SEPTEMBER, level=level, apprentice=apprentice, hired=hired)

    assert paid(month, "_evt0_crnz") == Decimal(waiting)
    assert paid(month, "_evt0_intg") == Decimal(top_up)


def test_the_tfr_stays_on_the_pay_of_the_training() -> None:
    """The top-up does not enter it."""
    month = run(
        9, _SEPTEMBER, level="D", apprentice=_apprentice(5), hired=date(2026, 4, 1)
    )

    assert paid(month, "tfr_2026-09-regular") == Decimal("135.59")


@pytest.mark.parametrize(
    ("injured", "year", "month", "top_up"),
    [
        (date(2026, 5, 11), 2026, 9, "231.15"),
        (date(2026, 3, 2), 2027, 1, "0"),
    ],
    ids=["past-the-91st-day", "past-the-last-band"],
)
def test_a_long_injury(injured: date, year: int, month: int, top_up: str) -> None:
    """The difference of INAIL as long as the firm owes a D its treatment."""
    result = run(
        month,
        WorkInjuryEvent(injured, date(2027, 1, 31)),
        year=year,
        level="D",
        apprentice=_apprentice(20),
        hired=date(2025, 1, 1),
    )

    assert paid(result, "_evt0_intg") == Decimal(top_up)
