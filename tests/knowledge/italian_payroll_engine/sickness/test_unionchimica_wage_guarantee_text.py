"""Unionchimica art. 45 B (text of 2009, PDF p. 209): ill in a cassa integrazione.

"In caso di riduzione o sospensione dell'orario di lavoro, con ricorso alla CIG, al
lavoratore già ammalato o che si ammali durante il periodo di CIG [...] verrà
garantito un trattamento economico, ad integrazione delle quote INPS, fino a
raggiungere l'80% delle percentuali di retribuzione sopra indicate, al lordo dei
contributi dovuti per legge".

Level D, 90.68 a day by 25:

- ill on 7-18 September, eleven days, 997.48, so 797.98: 272.04 x 80% = 217.63 of the
  three waiting days and, of the other eight, 725.44 x 80% = 580.35, of which INPS
  362.72 of an operaio; the firm 217.63.  An impiegato has 580.35 of the firm;
- ill since 20 May, September is at two thirds, 2,267.00 x 0.6667 = 1,511.41, so
  1,209.13 of an impiegato.  INPS alone gives an operaio more, 1,511.18.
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
    _run, ccnl="chimica-affini-pmi-unionchimica", level="D", hired=date(2026, 1, 1)
)
_SHORT = (date(2026, 9, 7), date(2026, 9, 18))
_LONG = (date(2026, 5, 20), date(2026, 9, 30))


@pytest.mark.parametrize(
    ("category", "days", "amounts"),
    [
        (OPERAIO, _SHORT, ("217.63", "362.72", "217.63")),
        (IMPIEGATO, _SHORT, ("217.63", "0", "580.35")),
        (OPERAIO, _LONG, ("0", "1511.18", "0")),
        (IMPIEGATO, _LONG, ("0", "0", "1209.13")),
    ],
    ids=["operaio", "impiegato", "operaio-two-thirds", "impiegato-two-thirds"],
)
def test_an_illness_in_a_reduction_of_the_hours(
    category: WorkerCategory, days: tuple[date, date], amounts: tuple[str, str, str]
) -> None:
    """The waiting days, the INPS and the firm."""
    month = run(
        9, SicknessEpisode("cig", *days, in_wage_guarantee=True), category=category
    )
    found = tuple(paid(month, item) for item in ("_crnz", "_inps", "_intg"))

    assert found == tuple(Decimal(a) for a in amounts)


@pytest.mark.parametrize(
    ("stated", "noticed", "amounts"),
    [
        (None, True, ("272.04", "362.72", "362.72")),
        (False, False, ("272.04", "362.72", "362.72")),
        (True, False, ("217.63", "362.72", "217.63")),
    ],
)
def test_the_whole_pay_has_a_notice_until_the_cassa_is_stated(
    stated: bool | None, noticed: bool, amounts: tuple[str, str, str]
) -> None:
    """Without the fact the run pays in full, can be paid and says what to state."""
    month = run(9, SicknessEpisode("ill", *_SHORT, in_wage_guarantee=stated))
    notices = [
        i for i in month.issues if i.code == "sickness_wage_guarantee_not_stated"
    ]

    assert tuple(paid(month, item) for item in ("_crnz", "_inps", "_intg")) == tuple(
        Decimal(a) for a in amounts
    )
    assert [n.blocks for n in notices] == [False] * noticed
    assert all("owes 80% of its sick pay" in n.message for n in notices)
