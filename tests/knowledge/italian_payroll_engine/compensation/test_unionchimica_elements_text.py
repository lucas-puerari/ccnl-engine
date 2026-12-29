"""Unionchimica arts. 32 and 35: the yearly amount without a premium, the cash.

Art. 32, renewal of 26 July 2016 (PDF p. 8): "nelle aziende nelle quali non sono
in atto premi aziendali collettivamente erogati, comunque denominati, o non è
contrattato un premio aziendale in essere collegato ad obiettivi, saranno
corrisposti importi perequativi".  Renewal of 8 March 2019 (pp. 12-13): A 106, B
122, C 133, E 173, F 186, G 207, H 229 a year, "corrisposti su base mensile
dividendo l'importo previsto per 12. In tal caso il suddetto importo non ha
alcuna incidenza sulla retribuzione diretta, indiretta o differita".  The table
leaves D out: 155, a reading declared.  A twelfth: 106 / 12 = 8.83, 122 / 12
= 10.17, 133 / 12 = 11.08, 155 / 12 = 12.92, 173 / 12 = 14.42, 186 / 12 = 15.50,
207 / 12 = 17.25, 229 / 12 = 19.08.

Art. 35, text of 2009 (pp. 189-190): B 65.07, C 71.75, D 79.02, E 83.15, F 95.03,
G 104.84, H 108.46 a month to who handles money with the risk of the errors.

Level D, 2,267.00 a month:

- ill eleven days from Monday to Saturday, the cash in the pay and the yearly
  amount not: 11 x (2,267.00 + 79.02) / 25 = 1,032.25;
- the tredicesima holds the cash alone: 2,267.00 + 79.02 = 2,346.02;
- TFR of the month: 2,267.00 / 13.5 = 167.93, less 0.5% of the 2,346.02 that
  pay contributions, 11.73: 156.20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", level="D", hired=date(2025, 1, 1)
)
_YEARLY = "ELEMENTO_PEREQUATIVO_2026-09-regular"
_CASH = "IND_CASSA_2026-09-regular"
_CASHIER = frozenset({"maneggio_denaro"})


@pytest.mark.parametrize(
    ("level", "twelfth", "cash"),
    [
        ("A", "8.83", "0"),
        ("B", "10.17", "65.07"),
        ("C", "11.08", "71.75"),
        ("D", "12.92", "79.02"),
        ("E", "14.42", "83.15"),
        ("F", "15.50", "95.03"),
        ("G", "17.25", "104.84"),
        ("H", "19.08", "108.46"),
    ],
    ids=list("ABCDEFGH"),
)
def test_the_amounts_of_the_levels(level: str, twelfth: str, cash: str) -> None:
    """The table of the cash starts at B."""
    category = {"A": OPERAIO, "H": WorkerCategory.QUADRO}.get(level, IMPIEGATO)
    month = run(
        9, level=level, category=category, company_premium=False, roles=_CASHIER
    )

    assert paid(month, _YEARLY) == Decimal(twelfth)
    assert paid(month, _CASH) == Decimal(cash)


def test_a_company_premium_takes_the_yearly_amount_away() -> None:
    """Not stated, it is paid with a notice; without the role no cash is."""
    premium = run(9, company_premium=True, roles=frozenset())
    unstated = run(9, roles=frozenset())

    assert paid(premium, _YEARLY) == paid(premium, _CASH) == 0
    assert paid(unstated, _YEARLY) == Decimal("12.92")
    assert "second_level_premium_unknown" in {i.code for i in unstated.notices}


def test_the_yearly_amount_enters_no_other_pay() -> None:
    """Out of the sick day and of the tredicesima; the cash is in both."""
    ill = SicknessEpisode(
        "september", date(2026, 9, 7), date(2026, 9, 18), hospital_stays=()
    )
    month = run(9, ill, category=IMPIEGATO, company_premium=False, roles=_CASHIER)
    extra = run(12, thirteenth=True, company_premium=False, roles=_CASHIER)

    assert paid(month, "_abs") == Decimal("1032.25")
    assert extra.period_gross == Decimal("2346.02")


def test_neither_is_in_the_tfr() -> None:
    """The closed list of art. 63 names none of the two."""
    month = run(9, company_premium=True, roles=_CASHIER)

    assert paid(month, "tfr_2026-09-regular") == Decimal("156.20")
