"""Unionchimica art. 45 B (PDF p. 209): no company treatment in the probation.

"Durante il periodo di conservazione del posto [...] viene assicurato al
lavoratore non in prova, assente per malattie o infortuni non professionali, un
trattamento economico complessivo".

Level D, 2,267.00 a month, ill from Monday 7 to Friday 18 September 2026: eleven
days from Monday to Saturday at 2,267.00 / 25 = 90.68 are 997.48 withheld.

- Operaio: INPS pays from the fourth day, eight days at 50%, 362.72.  After the
  probation the firm adds the three waiting days, 272.04, and the other half of
  the eight, 362.72: 634.76.
- Impiegato: INPS insures no impiegato of the industry.  After the probation the
  firm pays the 997.48, in it nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", level="D", hired=date(2026, 8, 3)
)
_ILL = SicknessEpisode(
    "september",
    date(2026, 9, 7),
    date(2026, 9, 18),
    has_dependants=True,
    hospital_stays=(),
)


@pytest.mark.parametrize(
    ("category", "until", "inps", "firm"),
    [
        (OPERAIO, date(2026, 11, 2), "362.72", "0"),
        (OPERAIO, date(2026, 9, 6), "362.72", "634.76"),
        (IMPIEGATO, date(2026, 11, 2), "0", "0"),
        (IMPIEGATO, date(2026, 9, 6), "0", "997.48"),
    ],
    ids=["operaio-in", "operaio-after", "impiegato-in", "impiegato-after"],
)
def test_the_firm_pays_after_the_probation_alone(
    category: WorkerCategory, until: date, inps: str, firm: str
) -> None:
    """In the probation the worker has what INPS pays, nothing more."""
    month = run(9, _ILL, category=category, probation_until=until)

    assert paid(month, "_abs") == Decimal("997.48")
    assert paid(month, "_inps") == Decimal(inps)
    assert paid(month, "_crnz") + paid(month, "_intg") == Decimal(firm)
