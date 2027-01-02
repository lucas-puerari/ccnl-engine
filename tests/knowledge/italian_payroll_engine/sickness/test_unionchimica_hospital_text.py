"""Unionchimica art. 45 A and B (text of 2009, PDF pp. 208-209): the hospital.

"Non daranno corso al raggiungimento del periodo di comporto [...] le degenze
ospedaliere debitamente certificate, per un periodo massimo complessivo di giorni
65 lavorativi"; "Qualora il periodo di conservazione del posto [...] venisse
superato per cause di degenze ospedaliere, il trattamento economico per il periodo
eccedente fino ad un massimo di giorni 65 lavorativi è pari al 50%".  No other pay
is named for a day in hospital: within the comporto it has the rate of its day.

Level D, 2,267.00 a month, 90.68 a day by 25, less than six years of service.

- The illness of 5 January - 10 April 2026 is 68 working days.  Ill again on 6-17
  July, 86 days after: 2/3.  Eleven days from Monday to Saturday, 997.48 x 0.6667 =
  665.02, in hospital or not.
- Ill from 8 May 2025 to 31 March 2026: Friday 13 March is the 215th working day.
  From Monday 2 to Saturday 14 March twelve days at a half, 12 x 90.68 / 2 = 544.08.
  In hospital from Monday 1 to Friday 5 December, five working days more, to
  Saturday 21 March: 18 x 90.68 / 2 = 816.12.

An operaio in July: three waiting days, 272.04 x 0.6667 = 181.37; INPS pays a half
of the other eight, 725.44 / 2 = 362.72, the firm the rest up to 2/3, 725.44 x
0.1667 = 120.93.  Without dependants, in hospital to the end, INPS pays two fifths,
145.09: "l'azienda integrerà [...] con un importo pari a quello previsto per i
lavoratori con carichi di famiglia", 120.93 again.

The right to the treatment "è subordinato al riconoscimento della malattia [...]
nonché del relativo trattamento economico da parte dell'INPS": an operaio INPS
denies has nothing.  INPS insures no impiegato of the industry, whose eleven days
stay whole, 997.48.  Who is not found by the check "perderà il trattamento economico
a carico dell'azienda per l'intero periodo di malattia".
"""

from __future__ import annotations

from dataclasses import replace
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
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", level="D", hired=date(2025, 1, 1)
)
_WINTER = SicknessEpisode("w", date(2026, 1, 5), date(2026, 4, 10), hospital_stays=())
_FIRST, _LAST = date(2026, 7, 6), date(2026, 7, 17)
_JULY = SicknessEpisode("july", _FIRST, _LAST, hospital_stays=())
_IN_HOSPITAL = replace(_JULY, hospital_stays=((_FIRST, _LAST),))
_LONG = SicknessEpisode("long", date(2025, 5, 8), date(2026, 3, 31), hospital_stays=())
_DECEMBER = ((date(2025, 12, 1), date(2025, 12, 5)),)


def _firm(result: PeriodResult) -> Decimal:
    return paid(result, "_crnz") + paid(result, "_intg")


def _hospital_codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues if "hospital" in i.code}


@pytest.mark.parametrize(
    "episode",
    [_JULY, _IN_HOSPITAL, replace(_JULY, hospital_stays=None)],
    ids=["at-home", "in-hospital", "not-stated"],
)
def test_a_stay_within_the_comporto_keeps_the_rate(episode: SicknessEpisode) -> None:
    """Two thirds, and no question on a stay that changes nothing."""
    result = run(7, episode, earlier=(_WINTER,), category=IMPIEGATO)

    assert _firm(result) == Decimal("665.02")
    assert _hospital_codes(result) == set()


@pytest.mark.parametrize(
    ("stays", "firm", "codes"),
    [
        ((), "544.08", set()),
        (_DECEMBER, "816.12", set()),
        (None, "544.08", {"sickness_hospital_stays_unknown"}),
    ],
    ids=["no-stay", "five-days", "not-stated"],
)
def test_a_stay_lengthens_the_half_pay(
    stays: tuple[tuple[date, date], ...] | None, firm: str, codes: set[str]
) -> None:
    """Past the 215 working days the stays add theirs, and must be stated."""
    result = run(3, replace(_LONG, hospital_stays=stays), category=IMPIEGATO)

    assert _firm(result) == Decimal(firm)
    assert _hospital_codes(result) == codes


@pytest.mark.parametrize(
    ("dependants", "inps"), [(True, "362.72"), (False, "145.09")], ids=["with", "none"]
)
def test_the_firm_does_not_make_up_the_two_fifths(dependants: bool, inps: str) -> None:
    """The same amount of the firm with dependants and without."""
    episode = replace(
        _IN_HOSPITAL, certified_until=date(2026, 7, 31), has_dependants=dependants
    )
    result = run(7, episode, earlier=(_WINTER,))

    assert paid(result, "_inps") == Decimal(inps)
    assert _firm(result) == Decimal("302.30")


@pytest.mark.parametrize(
    ("category", "missed", "firm"),
    [
        (OPERAIO, None, "0"),
        (IMPIEGATO, None, "997.48"),
        (OPERAIO, 14, "0"),
        (IMPIEGATO, 14, "0"),
    ],
    ids=["operaio-denied", "impiegato-denied", "operaio-missed", "impiegato-missed"],
)
def test_when_the_firm_owes_nothing(
    category: WorkerCategory, missed: int | None, firm: str
) -> None:
    """An illness INPS denies to who it insures; a missed check, for everyone."""
    episode = (
        replace(_JULY, inps_recognized=False)
        if missed is None
        else replace(_JULY, missed_check_on=date(2026, 7, missed))
    )
    result = run(7, episode, category=category)

    assert _firm(result) == Decimal(firm)


_SINCE_SEPTEMBER = SicknessEpisode(
    "l", date(2025, 9, 1), date(2026, 3, 13), hospital_stays=()
)


@pytest.mark.parametrize(
    ("hired", "earlier", "firm"),
    [
        (date(2025, 1, 1), (), "997.48"),
        (date(2025, 1, 1), (_WINTER,), "665.02"),
        (date(2025, 1, 1), (_SINCE_SEPTEMBER,), "498.74"),
        (date(2018, 1, 1), (_WINTER,), "1022.01"),
        (date(2018, 1, 1), (_SINCE_SEPTEMBER,), "681.37"),
    ],
    ids=["young-first", "young-66th", "young-131st", "senior-66th", "senior-131st"],
)
def test_the_bands_in_working_days(
    hired: date, earlier: tuple[SicknessEpisode, ...], firm: str
) -> None:
    """Art. 45 B: 65, 65, 85 working days to six years, 85, 65, 110 past them.

    An impiegato, whom the firm alone pays, ill on 6-17 July 2026 (11 working
    days) after no illness, after 68 working days or after 136.  Under six years
    11 x 2,267.00 / 25 = 997.48, then x 0.6667 = 665.02 and x 0.5 = 498.74.  Past
    six, two scatti: 11 x 2,322.76 / 25 = 1,022.01, then x 0.6667 = 681.37.
    """
    ill = SicknessEpisode("j", date(2026, 7, 6), date(2026, 7, 17), hospital_stays=())
    month = run(7, ill, category=IMPIEGATO, hired=hired, earlier=earlier)

    assert _firm(month) == Decimal(firm)
