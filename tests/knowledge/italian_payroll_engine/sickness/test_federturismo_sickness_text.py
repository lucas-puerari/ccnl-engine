"""Industria turistica, the sickness of every section (CCNL 14 November 2016).

Hotels, art. 183, PDF pp. 160-161 (open air firms art. 346, pp. 256-257;
harbours sent to the hotels, p. 193): "in modo da raggiungere complessivamente
la misura del settantacinque per cento per i giorni dal quarto al ventesimo e
cento per cento per i giorni dal ventunesimo in poi, della retribuzione
giornaliera netta"; "L'integrazione non è dovuta se l'INPS non riconosce per
qualsiasi motivo l'indennità a suo carico"; the first waiting day is of the
worker in a sickness not recognised past the third day.
Parks, art. 220, p. 187: the same with "ottanta per cento".
Travel firms and entertainment, arts. 212 and 248, pp. 180 and 213: "il cento
per cento della normale retribuzione per i primi tre giorni"; 75% to day 20,
100% after; "Le indennità a carico del datore di lavoro non sono dovute se
l'INPS non riconosce per qualsiasi motivo l'indennità".
Beaches, art. 242, pp. 203-204: "pari al ventotto per cento della retribuzione"
and the first three days.
Pubblici esercizi, art. 288, pp. 232-233: "indennità di malattia da
corrispondersi dall'INPS nella misura dell'80 per cento"; the first three days
"qualora la durata della malattia superi i cinque giorni".

Level C2 operaio, sick from Monday 2 to Tuesday 31 March 2026: three waiting
days, then 15 days Monday to Saturday to day 20 and 8 after.  The month is
1,671.59: 64.2919 a day over 26, and 75.4358 with the ratei, 3,343.18 / 300.

- Waiting days 192.88, two thirds of them 128.59.
- INPS (15 x 50% + 8 x 66.66%) x 75.4358 = 968.05; grossed up by the 9.757% of
  the worker, 1,072.71.
- Hotels: 64.2919 x (15 x 75% + 8) = 1,237.62, less 1,072.71: 164.91.
- Parks: 64.2919 x (15 x 80% + 8) = 1,285.84, less 1,072.71: 213.13.
- Entertainment on its own table (art. 246, p. 211), 1,796.56, 69.0985 a day:
  waiting days 207.30; gross, 1,330.15 - 968.05 = 362.10, 362.09 on the running
  total.
- Travel firms on their own table, 1,656.59, 63.7150 a day: waiting days
  191.15; 63.7150 x (15 x 75% + 8) = 1,226.51, less 968.05: 258.46.
- Small agencies (art. 203, p. 176, lowers the paga base alone), 1,643.16,
  63.1985 a day: 189.60; 1,216.57 less 968.05: 248.52.
- Beaches: 23 x 28% x 64.2919 = 414.04.
- Pubblici esercizi: 23 x 80% x 75.4358 = 1,388.02.

Art. 126, p. 130: 180 days "per anno, intendendosi per tale il periodo compreso
tra il 1° gennaio e il 31 dicembre"; INPS pays 180 days of a calendar year too.

- From 2 March 2026 they end on 28 August: 12 days Monday to Saturday, the 15th,
  a holiday, and 11 days.  The pay is rounded on its running total: 787.66,
  853.30 and 1,575.31, so 787.66, 65.64 and 722.01.  INPS 23 x 66.66% x 75.4358
  = 1,156.57, or 1,281.61 before the 9.757%.  Hotels 787.66 + 722.01 - 1,281.61
  = 228.06, and 65.64: 293.70.  Beaches 28% of the two, 220.54 + 202.16, and
  65.64: 488.34.
- From 3 November 2025, 59 days in 2025 and a new count from 1 January: they end
  on 29 June, 24 days without the 2nd.  INPS 1,206.86, or 1,337.34 before the
  9.757%; hotels 1,575.31 - 1,337.34 + 65.64 = 303.61.  March is paid whole, 26
  days: 1,307.42 and, in a hotel, 1,671.59 - 1,448.77 = 222.82.

Arts. 242 and 288, pp. 204 and 233: "non dovranno essere operate detrazioni dei
ratei di gratifica natalizia e di gratifica di ferie relativi ai periodi di
malattia".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    InpsSicknessBase,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_TEN_HOURS = OvertimeEvent(date(2026, 7, 14), Decimal(10), kind=OvertimeKind.WEEKDAY)
_WHOLE, _TWO, _TRAVEL = "192.88", "128.59", "191.15"
_INPS = "968.05"
_MARCH, _2025 = date(2026, 3, 2), date(2025, 11, 3)


def _sick(
    subsector: str | None,
    *,
    first: date = date(2026, 3, 2),
    last: date = date(2026, 3, 31),
    recognised: bool = True,
    month_pay: str = "1671.59",
    month: int | None = None,
) -> PeriodResult:
    base = InpsSicknessBase(
        theoretical_pay=Decimal(month_pay), recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s", first, last, inps_recognized=recognised, inps_base=base
    )
    return run(
        "regular",
        month or first.month,
        ccnl="industria-turistica-federturismo",
        events=(episode,),
        employment={"category": WorkerCategory.OPERAIO, "level_code": "C2"},
        employer={"subsector": subsector},
    )


def _paid(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [
        (None, {"crnz": _WHOLE, "inps": _INPS, "intg": "164.91"}),
        ("strutture_alberghiere", {"crnz": _WHOLE, "inps": _INPS, "intg": "164.91"}),
        ("porti_turistici", {"crnz": _WHOLE, "inps": _INPS, "intg": "164.91"}),
        ("aria_aperta", {"crnz": _WHOLE, "inps": _INPS, "intg": "164.91"}),
        ("parchi", {"crnz": _WHOLE, "inps": _INPS, "intg": "213.13"}),
        ("imprese_viaggi_turismo", {"crnz": _TRAVEL, "inps": _INPS, "intg": "258.46"}),
        ("agenzie_viaggio_minori", {"crnz": "189.60", "inps": _INPS, "intg": "248.52"}),
        (
            "aziende_intrattenimento",
            {"crnz": "207.30", "inps": _INPS, "intg": "362.09"},
        ),
        ("stabilimenti_balneari", {"crnz": _WHOLE, "inps": _INPS, "intg": "414.04"}),
        ("pubblici_esercizi", {"crnz": _WHOLE, "inps": "1388.02"}),
    ],
    ids=[
        "none",
        "hotels",
        "harbours",
        "open-air",
        "parks",
        "travel",
        "small-agency",
        "entertainment",
        "beach",
        "public",
    ],
)
def test_each_section_pays_its_own_sickness(
    subsector: str | None, paid: dict[str, str]
) -> None:
    """A whole March of sickness, recognised by INPS."""
    assert _paid(_sick(subsector)) == paid


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [
        ("strutture_alberghiere", {"crnz": _TWO}),
        ("aria_aperta", {"crnz": _TWO}),
        ("parchi", {"crnz": _TWO}),
        ("imprese_viaggi_turismo", {}),
        ("agenzie_viaggio_minori", {}),
        ("aziende_intrattenimento", {}),
        ("stabilimenti_balneari", {"crnz": _WHOLE}),
        ("pubblici_esercizi", {"crnz": _WHOLE}),
    ],
    ids=[
        "hotels",
        "open-air",
        "parks",
        "travel",
        "small-agency",
        "entertainment",
        "beach",
        "public",
    ],
)
def test_a_sickness_inps_denies(subsector: str, paid: dict[str, str]) -> None:
    """No top-up anywhere; the waiting days by the words of each section."""
    assert _paid(_sick(subsector, recognised=False)) == paid


@pytest.mark.parametrize(
    ("subsector", "days", "waiting"),
    [
        ("strutture_alberghiere", 3, _TWO),
        ("strutture_alberghiere", 4, _WHOLE),
        ("imprese_viaggi_turismo", 3, _TRAVEL),
        ("pubblici_esercizi", 5, None),
        ("pubblici_esercizi", 6, _WHOLE),
    ],
    ids=["hotels-3", "hotels-4", "travel-3", "public-5", "public-6"],
)
def test_the_waiting_days_by_length(
    subsector: str, days: int, waiting: str | None
) -> None:
    """Over three days in a hotel, over five in a pubblico esercizio."""
    result = _sick(subsector, last=date(2026, 3, 1 + days))
    assert _paid(result).get("crnz") == waiting


@pytest.mark.parametrize("recognised", [True, False], ids=["recognised", "denied"])
@pytest.mark.parametrize("subsector", ["strutture_alberghiere", "pubblici_esercizi"])
def test_a_holiday_in_a_sickness_is_a_whole_day(
    subsector: str, *, recognised: bool
) -> None:
    """Art. 86, p. 105: 8 December is worth 1,706.59 / 26 = 65.64.

    The sickness from the 1st to the 8th less the one that ends on the 7th.
    """
    totals = [
        sum(
            Decimal(v)
            for v in _paid(
                _sick(
                    subsector,
                    first=date(2026, 12, 1),
                    last=date(2026, 12, last),
                    recognised=recognised,
                    month_pay="1706.59",
                )
            ).values()
        )
        for last in (7, 8)
    ]
    assert totals[1] - totals[0] == Decimal("65.64")


@pytest.mark.parametrize(
    ("subsector", "first", "month", "paid"),
    [
        ("strutture_alberghiere", _MARCH, 8, {"inps": "1156.57", "intg": "293.70"}),
        ("stabilimenti_balneari", _MARCH, 8, {"inps": "1156.57", "intg": "488.34"}),
        ("strutture_alberghiere", _MARCH, 9, {}),
        ("strutture_alberghiere", _2025, 3, {"inps": "1307.42", "intg": "222.82"}),
        ("strutture_alberghiere", _2025, 6, {"inps": "1206.86", "intg": "303.61"}),
    ],
    ids=[
        "hotels-to-day-180",
        "beach-to-day-180",
        "after-day-180",
        "second-year",
        "second-year-to-day-180",
    ],
)
def test_the_180_days_are_of_the_calendar_year(
    subsector: str, first: date, month: int, paid: dict[str, str]
) -> None:
    """Both the job protection and INPS start again on 1 January."""
    result = _sick(subsector, first=first, last=date(2026, 9, 30), month=month)
    assert _paid(result) == paid


def _extra_months(subsector: str, *events: SicknessEpisode) -> list[Decimal]:
    """Return the 14th of June and the 13th of December, hired on 1 March 2026.

    Returns:
        The gross of the two runs.
    """
    state, gross = PeriodState.zero(), []
    steps = [("regular", m) for m in range(3, 7)] + [("fourteenth", 6)]
    steps += [("regular", m) for m in range(7, 12)] + [("thirteenth", 12)]
    for kind, month in steps:
        result = run(
            kind,
            month,
            ccnl="industria-turistica-federturismo",
            hired=date(2026, 3, 1),
            events=events if kind == "regular" and month < 7 else (),
            employment={"category": WorkerCategory.OPERAIO, "level_code": "C2"},
            employer={"subsector": subsector},
            opening=state,
        )
        state = result.closing_state
        if kind != "regular":
            gross.append(result.period_gross)
    return gross


@pytest.mark.parametrize("subsector", ["stabilimenti_balneari", "pubblici_esercizi"])
def test_a_sickness_takes_nothing_from_the_extra_months(subsector: str) -> None:
    """Four months sick: the 13th and the 14th of a worker never away."""
    base = InpsSicknessBase(Decimal("1671.59"), Decimal(0), paid_days=26)
    sick = SicknessEpisode(
        "s", _MARCH, date(2026, 6, 30), inps_recognized=True, inps_base=base
    )
    assert _extra_months(subsector, sick) == _extra_months(subsector)


def test_a_beach_worker_is_paid_the_hour_over_190() -> None:
    """Arts. 234 and 109, pp. 200 and 118: 44 hours for the non clerical staff.

    July 2026, ten hours at 30%: 1,706.59 x 1.30 x 10 / 190 = 116.77 for an
    operaio, over 172 = 128.99 for an impiegato and in a hotel.
    """
    paid = [
        amount(
            run(
                "regular",
                7,
                ccnl="industria-turistica-federturismo",
                events=(_TEN_HOURS,),
                employment={"category": category, "level_code": "C2"},
                employer={"subsector": subsector},
            ),
            "_evt0",
        )
        for category, subsector in (
            (WorkerCategory.OPERAIO, "stabilimenti_balneari"),
            (WorkerCategory.IMPIEGATO, "stabilimenti_balneari"),
            (WorkerCategory.OPERAIO, "strutture_alberghiere"),
        )
    ]
    assert paid == [Decimal("116.77"), Decimal("128.99"), Decimal("128.99")]
