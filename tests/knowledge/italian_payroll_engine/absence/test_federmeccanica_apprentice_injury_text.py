"""Federmeccanica 22 November 2025, apprenticeship annex art. 10 (PDF p. 227).

"Per quanto riguarda il periodo di conservazione del posto e il trattamento
economico per infortunio e malattia dell'apprendista non in prova, si applica
quanto previsto dagli artt. 1 e 2": in the probation the law alone is due.

C3 at 85%: 2,211.43 x 0.85 = 1,879.72, a day 1,879.72 / 26 = 72.297.  INAIL
60% of 1,879.72 / 173 x 40 / 6 x 13 / 12 = 47.0835 each calendar day
from the fourth (including a twelfth for the 13th month).

Hired on 1 September 2026, injured on the 14th to the 30th:
- the waiting days, 15 to 17: 3 x 72.297 = 216.89, by the law 60% = 130.13;
- INAIL from the 18th, 13 days: 612.09, which the employer advances by art. 1
  (pp. 156-157); in the probation it does not, INAIL pays the worker;
- top-up of the CCNL, eleven paid days: 795.27 - 612.09 / 0.9386 = 143.14, as
  an apprentice pays 5.84% + 0.30% to the INPS; in the probation none.

Hired on 1 December, injured on the 2nd to the 31st: the 8th, the 25th and the
26th are brought to the whole pay by art. 9 (p. 124), a clause of its own:
3 x (72.297 - 47.0835) = 75.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_FIRST_YEAR = Apprentice(0, "professionalizzante_36")
_HIRED = date(2026, 9, 1)
_INJURY = WorkInjuryEvent(date(2026, 9, 14), date(2026, 9, 30))


def test_the_probation_leaves_the_pay_of_the_law() -> None:
    """60% of the waiting days; INAIL pays the worker itself, no top-up."""
    result = run(
        9,
        _INJURY,
        apprentice=_FIRST_YEAR,
        hired=_HIRED,
        probation_until=date(2026, 9, 14),
    )

    assert paid(result, "_crnz") == Decimal("130.13")
    assert paid(result, "_inail") == 0
    assert paid(result, "_intg") == 0


@pytest.mark.parametrize(
    "until",
    [
        pytest.param(date(2026, 9, 13), id="probation-over"),
        pytest.param(None, id="end-not-stated"),
    ],
)
def test_past_the_probation_the_ccnl_pays(until: date | None) -> None:
    """The whole waiting days and the top-up up to the net pay."""
    result = run(
        9, _INJURY, apprentice=_FIRST_YEAR, hired=_HIRED, probation_until=until
    )

    assert paid(result, "_crnz") == Decimal("216.89")
    assert paid(result, "_inail") == Decimal("612.09")
    assert paid(result, "_intg") == Decimal("143.14")


def test_the_holiday_keeps_its_own_clause() -> None:
    """Three holidays in the injury, each less the INAIL of the day."""
    result = run(
        12,
        WorkInjuryEvent(date(2026, 12, 2), date(2026, 12, 31)),
        apprentice=_FIRST_YEAR,
        hired=date(2026, 12, 1),
        probation_until=date(2026, 12, 31),
    )

    assert paid(result, "_crnz") == Decimal("130.13")
    assert paid(result, "_intg") == Decimal("75.65")
