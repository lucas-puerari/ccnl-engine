"""DMO arts. 47 and 172: the apprentice who is ill or injured.

Testo Unico of 29 September 2025.  Art. 47 (PDF p. 24): "Per i primi tre giorni di
malattia, limitatamente a sei eventi morbosi in ragione d'anno, ad una indennità
pari al 60% della retribuzione lorda", and 60% "In caso di ricovero ospedaliero e
per tutta la durata dello stesso", "a decorrere dal superamento del periodo di
prova".  Art. 170 (p. 52) pays the employer's share of the sickness to no
apprentice.  Art. 172 c. 5 (p. 53): the measures of points 2) and 3) are
"rispettivamente nell'80% e nel 90%".

An apprentice for level IV in the fifteenth month is paid at level VI: 1,019.94 +
519.76 = 1,539.70 a month in March 2026, 59.2192 a day (a 26th).

- Ill or injured from 2 March: the three waiting days, 3 x 0.60 x 59.2192 = 106.60;
  still in the probation, none in an illness.
- In hospital from 5 to 14 March, nine working days: 9 x 0.60 x 59.2192 = 319.78; at
  home the employer pays nothing past the third day.
- Injured from 2 to 14 March: from 6 March INAIL pays 9 x 0.60 x 1,539.70 / 168 x 40
  / 6 x 14 / 12 = 384.93, above the 80% of eight working days, 379.00: the top-up is
  zero.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 14)
_HOSPITAL = ((date(2026, 3, 5), _LAST),)


def _paid(event: SicknessEpisode | WorkInjuryEvent, item: str) -> list[Decimal]:
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(months_elapsed=14, track="standard_II_V"),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    return amounts(result, f"2026-03-regular_evt0_{item}")


@pytest.mark.parametrize(
    ("stays", "top_up"), [((), []), (_HOSPITAL, ["319.78"])], ids=["home", "hospital"]
)
def test_the_sickness_of_art_47(
    stays: tuple[tuple[date, date], ...], top_up: list[str]
) -> None:
    """60% of the waiting days, and of the days in hospital."""
    episode = SicknessEpisode("E1", _FIRST, _LAST, hospital_stays=stays)

    assert _paid(episode, "crnz") == [Decimal("106.60")]
    assert _paid(episode, "intg") == [Decimal(a) for a in top_up]


def test_the_waiting_days_stop_after_six_illnesses() -> None:
    """The seventh of the year pays none."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.apprentice_sickness_rules is not None
    by_event = work.apprentice_sickness_rules.carenza_by_event

    assert by_event is not None
    assert (by_event.from_event, by_event.rates) == (7, (Decimal(0),))


def test_the_injury_of_art_172() -> None:
    """The waiting days at 60%, then 80% of the net pay."""
    injury = WorkInjuryEvent(_FIRST, _LAST)

    assert _paid(injury, "crnz") == [Decimal("106.60")]
    assert _paid(injury, "intg") == []
