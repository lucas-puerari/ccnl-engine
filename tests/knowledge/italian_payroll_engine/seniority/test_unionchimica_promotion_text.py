"""Unionchimica art. 29 (text of 2009, PDF p. 178): the scatti on a promotion.

"in caso di passaggio ad un parametro superiore, il lavoratore manterrà l'importo
degli scatti maturati e [...] l'importo sarà diviso per il valore dello scatto
corrispondente al nuovo parametro"; "La frazione di biennio in corso al momento
del passaggio di parametro sarà utile"; nota a verbale: who has five "matureranno
la frazione di scatto residua trascorsi 24 mesi dal passaggio di parametro".

From D, 13.94 an increment, to E, 15.49; the pay of September 2026.

- Hired on 1 September 2020, promoted in March 2026 with two increments: the
  third matures on the sixth year, 2 x 13.94 + 15.49 = 43.37.
- Hired on 1 January 2010, five increments, 69.70.  Promoted in March 2024, 30
  months before: the part left is matured, up to 5 x 15.49 = 77.45.  Promoted in
  December 2024, 21 months before: still 69.70, though the sixteenth year of
  service ended in between.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hired", "promoted", "scatti"),
    [
        (date(2020, 9, 1), date(2026, 3, 1), "43.37"),
        (date(2010, 1, 1), date(2024, 3, 1), "77.45"),
        (date(2010, 1, 1), date(2024, 12, 1), "69.70"),
    ],
    ids=["two-and-one", "five-after-24-months", "five-before-24-months"],
)
def test_the_scatti_kept_on_a_promotion(
    hired: date, promoted: date, scatti: str
) -> None:
    """The amount kept, and the later increments at the new amount."""
    month = run(
        9,
        ccnl="chimica-affini-pmi-unionchimica",
        level="E",
        category=IMPIEGATO,
        hired=hired,
        seniority=SeniorityFact(
            months=0,
            as_of=hired,
            source=SenioritySource.EMPLOYER_RECORDS,
            promotion=SeniorityPromotion(promoted, "D"),
        ),
    )

    assert paid(month, "seniority_2026-09-regular") == Decimal(scatti)
