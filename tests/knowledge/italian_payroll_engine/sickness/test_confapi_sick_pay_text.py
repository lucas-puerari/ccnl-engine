"""Sickness pay of Unionmeccanica-Confapi, art. 55 (CCNL 2017, pp. 135-139).

Up to three years of service 60 days at full pay and 120 at half; to six 90
and 180, past six 120 and 240, over the three years before each episode.  The
pay reaches 'il normale trattamento economico complessivo netto': the INPS
share of an operaio stands for the gross / 0.9051; an impiegato has none.

Level 5 with one scatto: 2,235.84 to May, 85.994 a day of 26; 2,285.84 from
June, 87.917.

- 2-31 March: 3 waiting days 257.98; operaio 15 days at 50% and 8 at 66.66% of
  INPS, 1,103.55: 23 x 85.994 - 1,103.55 / 0.9051 = 758.61; impiegato 1,977.86;
- 14-18 September, five days of work, impiegato: 263.75 + 175.84 at full pay,
  131.88 + 87.92 at half;
- the eighth absence of up to five days counts double: with 55 days used of 60,
  two days are paid whole and three half, 219.79 + 87.92;
- past the comporto nothing; a certified disability adds 30 days at half pay
  (renewal of 4 June 2026, pp. 27-28): 131.88 + 1,011.05 for September;
- a check that does not find the worker (p. 135): nothing for the first ten
  days of the illness, half later: 17 days, 1,461.89 / 2 = 730.95.  The days an
  earlier check confirmed stay whole: to 10 March 5 days of the 23, one lost,
  17 at half = 13.5 x 85.994 = 1,160.92; the INPS share is not touched;
- a stay in hospital of more than ten days (p. 139) does not use the days at
  full pay: September in hospital after 150 days of illness is 2,285.84, at
  home the half, 1,142.92;
- an illness of more than 21 days (p. 139, letter b) leaves out 60 days too: at
  home since 4 April the whole pay lasts 120 days, to 1 August.  July is
  2,285.84; August has the 1st and the holiday of the 15th whole and 24 days
  half, 14 x 87.917 = 1,230.84, a cent more in the two roundings.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("metalmeccanico-confapi")


_SEPT = date(2026, 9, 1)
_HALF = date(2026, 4, 4)


def _ill(first: date, days: int) -> SicknessEpisode:
    last = first + timedelta(days=days - 1)
    return SicknessEpisode(f"ill-{first}", first, last)


def _earlier(count: int) -> tuple[SicknessEpisode, ...]:
    """Return ``count`` illnesses of 20 days, one every two months of 2025.

    Returns:
        The episodes, none of more than 21 days.
    """
    return tuple(_ill(date(2025, 1 + 2 * n, 6), 20) for n in range(count))


@pytest.mark.parametrize(
    ("category", "integration"),
    [
        pytest.param(OPERAIO, "758.61", id="operaio"),
        pytest.param(IMPIEGATO, "1977.86", id="impiegato"),
    ],
)
def test_the_integration_reaches_the_net_pay(
    category: WorkerCategory, integration: str
) -> None:
    """2-31 March: the net pay is the one of the month worked, to a cent."""
    result = run(3, _ill(date(2026, 3, 2), 30), category=category)
    worked = run(3, category=category)

    assert paid(result, "_crnz") == Decimal("257.98")
    assert paid(result, "_intg") == Decimal(integration)
    assert abs(result.period_net - worked.period_net) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("hired", "illnesses", "whole"),
    [
        pytest.param(date(2024, 1, 1), 2, True, id="to-3-years-40-days"),
        pytest.param(date(2024, 1, 1), 3, False, id="to-3-years-60-days"),
        pytest.param(date(2022, 1, 1), 4, True, id="to-6-years-80-days"),
        pytest.param(date(2022, 1, 1), 5, False, id="to-6-years-100-days"),
        pytest.param(date(2015, 1, 1), 5, True, id="past-6-years-100-days"),
        pytest.param(date(2015, 1, 1), 6, False, id="past-6-years-120-days"),
    ],
)
def test_the_days_at_full_pay(hired: date, illnesses: int, whole: bool) -> None:
    """Five days after 40 to 120 days of illness in the three years."""
    earlier = _earlier(illnesses)
    result = run(
        9, _ill(date(2026, 9, 14), 5), category=IMPIEGATO, hired=hired, earlier=earlier
    )
    taken = paid(result, "_abs")
    kept = paid(result, "_crnz") + paid(result, "_intg")
    assert abs(kept - (taken if whole else taken / 2)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("short", "waiting", "integration"),
    [
        pytest.param(6, "263.75", "175.84", id="seventh"),
        pytest.param(7, "219.79", "87.92", id="eighth"),
    ],
)
def test_the_eighth_short_absence_counts_double(
    short: int, waiting: str, integration: str
) -> None:
    """After 20 days of illness and six or seven absences of five days."""
    before = tuple(
        _ill(date(2025, 10, 6) + timedelta(days=28 * n), 5) for n in range(short)
    )
    result = run(
        9,
        _ill(date(2026, 9, 7), 5),
        category=IMPIEGATO,
        earlier=(_ill(date(2025, 9, 1), 20), *before),
    )
    assert paid(result, "_crnz") == Decimal(waiting)
    assert paid(result, "_intg") == Decimal(integration)


@pytest.mark.parametrize(
    ("roles", "waiting", "integration"),
    [
        pytest.param(frozenset[str](), "0", "0", id="past-the-comporto"),
        pytest.param(
            frozenset({"certified_disability"}), "131.88", "1011.05", id="disability"
        ),
    ],
)
def test_the_month_added_for_a_disability(
    roles: frozenset[str], waiting: str, integration: str
) -> None:
    """The six months used by three illnesses, then September."""
    earlier = tuple(
        _ill(first, 60)
        for first in (date(2025, 1, 1), date(2025, 6, 2), date(2026, 1, 7))
    )
    result = run(
        9,
        _ill(date(2026, 9, 1), 30),
        category=IMPIEGATO,
        earlier=earlier,
        roles=roles,
    )
    assert paid(result, "_crnz") == Decimal(waiting)
    assert paid(result, "_intg") == Decimal(integration)


@pytest.mark.parametrize(
    ("category", "missed", "checked", "waiting", "integration", "inps"),
    [
        pytest.param(IMPIEGATO, 10, None, "0", "730.95", "0", id="impiegato"),
        pytest.param(OPERAIO, 10, None, "0", "219.52", "1103.55", id="operaio"),
        pytest.param(
            IMPIEGATO, 20, 10, "257.98", "1160.92", "0", id="checked-to-the-10th"
        ),
    ],
)
def test_a_check_that_does_not_find_the_worker(
    category: WorkerCategory,
    missed: int,
    checked: int | None,
    waiting: str,
    integration: str,
    inps: str,
) -> None:
    """2-31 March: the pay of the firm alone is lost."""
    episode = SicknessEpisode(
        "march",
        date(2026, 3, 2),
        date(2026, 3, 31),
        missed_check_on=date(2026, 3, missed),
        checked_until=None if checked is None else date(2026, 3, checked),
    )
    result = run(3, episode, category=category)
    assert paid(result, "_crnz") == Decimal(waiting)
    assert paid(result, "_intg") == Decimal(integration)
    assert paid(result, "_inps") == Decimal(inps)


@pytest.mark.parametrize(
    ("in_hospital", "integration"),
    [
        pytest.param(True, "2285.84", id="hospital"),
        pytest.param(False, "1142.92", id="home"),
    ],
)
def test_a_long_stay_in_hospital_is_paid_whole(
    in_hospital: bool, integration: str
) -> None:
    """September after five months of the same illness."""
    stays = ((date(2026, 9, 1), date(2026, 9, 30)),) if in_hospital else ()
    episode = SicknessEpisode(
        "long", date(2026, 4, 1), date(2026, 9, 30), hospital_stays=stays
    )
    result = run(9, episode, category=IMPIEGATO)
    assert paid(result, "_intg") == Decimal(integration)


@pytest.mark.parametrize(
    ("days", "lost"),
    [
        pytest.param(10, "0.00", id="ten-days"),
        pytest.param(11, "19.90", id="eleven-days"),
        pytest.param(30, "338.37", id="the-month"),
    ],
)
def test_the_raise_of_the_line_workers_in_an_illness(days: int, lost: str) -> None:
    """Art. 7 XI a) (p. 43): the 30% "con i limiti di tempo" of point V, ten days.

    517.51 a month, 19.904 a day of 26.  Ill from Tuesday 1 September: the
    eleventh day is a Friday, and 17 days without Sundays are left, 338.37.
    """
    roles = frozenset({"stesura_linee"})
    result = run(9, _ill(date(2026, 9, 1), days), category=IMPIEGATO, roles=roles)
    kept = paid(result, "_crnz") + paid(result, "_intg")

    assert paid(result, "_abs") - kept == Decimal(lost)


@pytest.mark.parametrize(
    ("category", "since", "net", "integration", "waiting"),
    [
        pytest.param(OPERAIO, _SEPT, None, "759.39", "263.75", id="no-cig"),
        pytest.param(OPERAIO, _SEPT, "1700", "351.80", "263.75", id="operaio"),
        pytest.param(OPERAIO, _SEPT, "1300", "0", "173.61", id="the-waiting-days"),
        pytest.param(OPERAIO, _SEPT, "1100", "0", "0", id="inps-gives-more"),
        pytest.param(
            OPERAIO, _SEPT, "5000", "759.39", "263.75", id="the-ordinary-pay-at-most"
        ),
        pytest.param(IMPIEGATO, _SEPT, "1700", "1614.50", "263.75", id="impiegato"),
        pytest.param(OPERAIO, _HALF, "1700", "194.74", "0", id="operaio-at-half-pay"),
        pytest.param(
            IMPIEGATO, _HALF, "1700", "1878.25", "0", id="impiegato-at-half-pay"
        ),
    ],
)
def test_an_illness_in_a_reduction_of_the_hours(
    category: WorkerCategory,
    since: date,
    net: str | None,
    integration: str,
    waiting: str,
) -> None:
    """Art. 25 (p. 96): topped up to "il medesimo trattamento globale netto".

    Ill for the whole of September: INPS gives an operaio 14 days at 50% and 9
    at 66.66%, 615.42 + 527.45 = 1,142.87, and an impiegato nothing.  The
    employer adds, before the 9.49% of the worker, (1,700 - 1,142.87) / 0.9051
    = 615.55, (1,300 - 1,142.87) / 0.9051 = 173.61, or 1,700 / 0.9051 =
    1,878.25; never more than the pay of the days not ill.

    Ill since 4 April the month is at half pay, 1,142.92, and the net to reach
    is the same: INPS gives 26 days at 66.66%, 1,523.74, and the employer
    (1,700 - 1,523.74) / 0.9051 = 194.74, or the whole 1,878.25.
    """
    episode = SicknessEpisode(
        "cig",
        since,
        date(2026, 9, 30),
        wage_guarantee_net=None if net is None else Decimal(net),
    )
    result = run(9, episode, category=category)

    assert paid(result, "_intg") == Decimal(integration)
    assert paid(result, "_crnz") == Decimal(waiting)


@pytest.mark.parametrize(
    ("month", "integration"),
    [pytest.param(7, "2285.84", id="july"), pytest.param(8, "1230.85", id="august")],
)
def test_a_long_illness_is_paid_whole_for_sixty_days_more(
    month: int, integration: str
) -> None:
    """The hundred and twentieth day of an illness of 4 April is 1 August."""
    result = run(month, _ill(_HALF, 150), category=IMPIEGATO)

    assert paid(result, "_intg") == Decimal(integration)


def test_each_month_has_its_own_net_pay_of_the_reduced_hours() -> None:
    """August (700 - 307.71) / 0.9051 = 433.42, 263.75 on the waiting days.

    September, on the episode the August run recorded: INPS gives 7 days at
    50% and 19 at 66.66%, 1,421.21; (1,700 - 1,421.21) / 0.9051 = 308.02.
    """
    start, end = date(2026, 8, 20), date(2026, 9, 30)
    august = SicknessEpisode("cig", start, end, wage_guarantee_net=Decimal(700))
    first = run(8, august, category=OPERAIO)
    september = SicknessEpisode("cig", start, end, wage_guarantee_net=Decimal(1700))
    second = run(
        9,
        september,
        category=OPERAIO,
        earlier=first.closing_state.accrual.sickness_episodes,
    )

    assert paid(first, "_crnz") + paid(first, "_intg") == Decimal("433.42")
    assert paid(second, "_intg") == Decimal("308.02")
