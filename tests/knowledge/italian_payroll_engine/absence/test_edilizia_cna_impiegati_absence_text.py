"""Building crafts: the illness of an impiegato and the accrual of a month off.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.

- Art. 66 (pp. 93-94): to two years of service the whole pay for six months; to
  six years the whole pay for six months and 50% for the rest; past six years the
  whole pay for six months, 75% for three and 50% for the rest.  With several
  illnesses, three months past the six: the first in full, the others at 50%.
- Allegato B, point 4 (p. 158): with no work paid in the month, "le imposte ed i
  contributi effettivi sugli accantonamenti" come off the 18.5% itself.  Level 3
  operaio, March 2026, 22 days of 8 hours at 11.240289: 18.5% of 1,978.29 is
  365.98.  The contributions are 100.21 on 1,056.00: 34.73 of it.  The IRPEF of
  the run is 178.30 on 1,943.16: 30.39 of the other 331.25.  Left, 300.86.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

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


def _share(
    hired: date, episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...] = ()
) -> tuple[Decimal, Decimal]:
    month = run(
        3,
        episode,
        ccnl=_ID,
        level="5",
        category=IMPIEGATO,
        hired=hired,
        earlier=earlier,
    )
    return paid(month, "_abs"), paid(month, "_crnz") + paid(month, "_intg")


@pytest.mark.parametrize(
    ("hired", "since", "rate"),
    [
        (date(2025, 1, 1), date(2026, 3, 2), "1"),
        (date(2022, 1, 1), date(2025, 8, 1), "0.5"),
        (date(2018, 1, 1), date(2026, 3, 2), "1"),
        (date(2018, 1, 1), date(2025, 8, 1), "0.75"),
        (date(2018, 1, 1), date(2025, 5, 1), "0.5"),
    ],
    ids=[
        "two-years",
        "six-years-month-8",
        "senior-month-1",
        "senior-month-8",
        "senior-month-11",
    ],
)
def test_one_illness_of_an_impiegato(hired: date, since: date, rate: str) -> None:
    """The share of the pay withheld in March, by service and month of illness."""
    withheld, firm = _share(hired, _ill(since))

    assert withheld > 0
    assert firm == (withheld * Decimal(rate)).quantize(Decimal("0.01"), ROUND_HALF_UP)


@pytest.mark.parametrize(
    ("ended", "rate"),
    [(date(2025, 9, 30), "1"), (date(2025, 11, 30), "0.5")],
    ids=["first-added-month", "third-added-month"],
)
def test_several_illnesses_add_three_months(ended: date, rate: str) -> None:
    """After one from 1 April 2025, a second on 2 March 2026, under two years."""
    earlier = (_ill(date(2025, 4, 1), ended),)
    withheld, firm = _share(date(2025, 1, 1), _ill(date(2026, 3, 2)), earlier)

    assert withheld > 0
    assert firm == (withheld * Decimal(rate)).quantize(Decimal("0.01"), ROUND_HALF_UP)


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
