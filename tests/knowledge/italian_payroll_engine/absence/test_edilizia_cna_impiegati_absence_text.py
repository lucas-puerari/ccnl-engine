"""Building crafts: the illness of an impiegato and the accrual of a month off.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.

- Art. 66 (pp. 93-94): to two years of service the whole pay for six months; to
  six years the whole pay for six months and 50% for the rest; past six years the
  whole pay for six months, 75% for three and 50% for the rest.  With several
  illnesses, three months past the six: the first in full, the others at 50%.
  The pay is that of art. 48 elements 1 to 8, on 173 hours: minimo, contingenza,
  scatti, and the EDR as a continuing and fixed sum (element 7).
- Allegato B, point 4 (p. 158): with no work paid in the month, "le imposte ed i
  contributi effettivi sugli accantonamenti" come off the 18.5% itself.  Level 3
  operaio, March 2026, 22 days of 8 hours at 11.240289: 18.5% of 1,978.29 is
  365.98.  The contributions are 100.21 on 1,056.00: 34.73 of it.  The IRPEF of
  the run is 178.30 on 1,943.16: 30.39 of the other 331.25.  Left, 300.86.
  The 1,943.16 is the gross 2,093.80 less 100.21 of contributions and 50.43 of
  renewal pay under the substitute tax.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna"
_LAST = date(2026, 3, 13)


def _ill(first: date, last: date = _LAST) -> SicknessEpisode:
    return SicknessEpisode(f"from-{first}", first, last)


def _firm(
    hired: date, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> Decimal:
    month = run(
        3,
        episode,
        ccnl=_ID,
        level="5",
        category=IMPIEGATO,
        hired=hired,
        earlier=earlier,
    )
    return paid(month, "_crnz") + paid(month, "_intg")


@pytest.mark.parametrize(
    ("hired", "since", "firm"),
    [
        (date(2025, 1, 1), date(2026, 3, 2), "1007.76"),
        (date(2022, 1, 1), date(2025, 8, 1), "509.69"),
        (date(2018, 1, 1), date(2026, 3, 2), "1030.97"),
        (date(2018, 1, 1), date(2025, 8, 1), "773.23"),
        (date(2018, 1, 1), date(2025, 5, 1), "515.49"),
    ],
    ids=[
        "two-years",
        "six-years-month-8",
        "senior-month-1",
        "senior-month-8",
        "senior-month-11",
    ],
)
def test_one_illness_of_an_impiegato(hired: date, since: date, firm: str) -> None:
    """What the firm pays of 2-13 March, by service and month of illness.

    80 hours of 173 of the month: 2,179.28 with no scatto is 1,007.76; 2,204.38
    with two, half is 509.69; 2,229.48 with four is 1,030.97, 75% 773.23, half
    515.49.
    """
    assert _firm(hired, _ill(since)) == Decimal(firm)


@pytest.mark.parametrize(
    ("ended", "firm"),
    [(date(2025, 9, 30), "1007.76"), (date(2025, 11, 30), "503.88")],
    ids=["first-added-month", "third-added-month"],
)
def test_several_illnesses_add_three_months(ended: date, firm: str) -> None:
    """After one from 1 April 2025, a second on 2 March 2026, under two years.

    The whole 1,007.76 in the first added month, half of it later.
    """
    earlier = (_ill(date(2025, 4, 1), ended),)

    assert _firm(date(2025, 1, 1), _ill(date(2026, 3, 2)), earlier) == Decimal(firm)


def test_a_month_without_work_bears_its_own_withholdings() -> None:
    """The 18.5% less its share of the contributions and of the IRPEF."""
    episode = SicknessEpisode(
        "march",
        date(2026, 3, 1),
        date(2026, 3, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    month = building_payslip(
        f"{_ID} 3 operaio", hours=0, events=(episode,), hired=date(2020, 1, 1)
    )

    assert paid(month, "_cassa_edile_sickness0") == Decimal("365.98")
    assert paid(month, "_cassa_edile_sickness0_accrual") == Decimal("300.86")
