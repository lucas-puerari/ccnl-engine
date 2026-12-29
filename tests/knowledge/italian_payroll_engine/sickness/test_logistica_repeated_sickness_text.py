"""Logistica art. 54 bis c. 4, the repeated sickness (p. 66).

Read on the page image: for the sicknesses "che iniziano il giorno precedente o
successivo a giornate non lavorative" the pay of the "primi tre giorni" is 75%
in the fourth event of the calendar year, 50% in the fifth, 25% in the sixth and
nothing from the seventh; not for the hospital stays, the diseases of INPS
circular 95/2016 and the first prognosis of at least 7 days.  It needs a check
with the unions in the company (c. 3).

One sick day on each Monday of March 2026, the first four in both CCNLs:

- staff, level 3: 1,946.84 / 22 = 88.49 a day, the fourth 88.49 x 0.75 = 66.37;
- travelling, C3: 2,021.61 / 22 = 91.891, the fourth day 91.88 by the rounding
  of the month, x 0.75 = 68.91.

The fifth pays 44.25, the sixth 22.12 and the seventh nothing.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_MONDAYS = tuple(date(2026, 3, 2) + timedelta(days=7 * n) for n in range(4))
_UNKNOWN = "sickness_short_absence_exemption_unknown"


def _waiting_pay(
    ccnl_id: str,
    level: str,
    *,
    out: bool | None,
    legacy: bool = False,
    days: tuple[date, ...] = _MONDAYS,
) -> tuple[list[str], bool]:
    """Run March 2026 with a sick day on each of ``days``.

    Returns:
        The pay of each sick day, and whether the exemption is asked for.
    """
    result = commercio_run(
        *(
            SicknessEpisode(f"S{n}", day, day, short_absence_exempt=out)
            for n, day in enumerate(days)
        ),
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        employer=EmployerProfile(
            headcount=Headcount(20), legacy_section_applicable=legacy
        ),
    )
    paid = [str(i.amount) for i in result.pay_items if i.item_id.endswith("_crnz")]
    return paid, _UNKNOWN in {i.code for i in result.issues}


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_fourth_sickness_of_the_staff() -> None:
    """22.12 less for the fourth; whole when the event is out."""
    paid = _waiting_pay(_STAFF, "3", out=False)
    assert paid == (["88.49", "88.50", "88.49", "66.37"], False)
    whole = _waiting_pay(_STAFF, "3", out=True)
    assert whole == (["88.49", "88.50", "88.49", "88.49"], False)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_fourth_sickness_of_a_driver() -> None:
    """22.97 less for the fourth."""
    paid, asked = _waiting_pay(_TRAVEL, "C3", out=False)
    assert (paid[-1], asked) == ("68.91", False)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_fourth_sickness_in_section_two() -> None:
    """Art. 77 c. 8 is named too: the same share of the same pay."""
    paid, _ = _waiting_pay(_STAFF, "3", out=False, legacy=True)
    whole, _ = _waiting_pay(_STAFF, "3", out=True, legacy=True)
    assert Decimal(paid[-1]) == (Decimal(whole[-1]) * 3 / 4).quantize(Decimal("0.01"))


@pytest.mark.parametrize("ccnl_id", [_STAFF, _TRAVEL])
def test_not_stated_it_is_paid_whole_and_asked_for(ccnl_id: str) -> None:
    """Asked for from the fourth event alone."""
    level = "3" if ccnl_id == _STAFF else "C3"
    paid, asked = _waiting_pay(ccnl_id, level, out=None)
    assert asked
    assert Decimal(paid[-1]) > Decimal(88)
    assert not _waiting_pay(ccnl_id, level, out=None, days=_MONDAYS[:3])[1]


def test_from_the_fifth_to_the_seventh() -> None:
    """44.25, 22.12 and nothing: seven sick days apart in one month."""
    days = tuple(date(2026, 3, n) for n in (2, 6, 9, 13, 16, 20, 23))
    paid, _ = _waiting_pay(_STAFF, "3", out=False, days=days)
    assert [Decimal(p) for p in paid[3:]] == [
        Decimal(x) for x in ("66.37", "44.25", "22.12")
    ]
