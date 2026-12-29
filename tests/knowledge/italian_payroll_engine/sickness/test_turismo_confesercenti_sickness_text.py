"""Turismo Confesercenti, the sickness of every section (CNEL 246905).

Hotels, art. 236, PDF pp. 166-167 (campsites art. 281, p. 190; harbours by
art. 252, p. 176): "in modo da raggiungere complessivamente la misura del
settantacinque per cento per i giorni dal quarto al ventesimo e del cento per
cento per i giorni dal ventunesimo in poi, della retribuzione giornaliera
netta"; c. 4: "L'integrazione non è dovuta se l'INPS non riconosce per
qualsiasi motivo l'indennità a suo carico"; c. 5: the first waiting day is of
the worker in a sickness not recognised past the third day.
Pubblici esercizi, art. 322, p. 215: "indennità di malattia da corrispondersi
dall'INPS nella misura dell'80 per cento"; the first three days "qualora la
durata della malattia superi i cinque giorni".
Beaches and day hotels, arts. 366 and 387, pp. 238-239 and 249-250: "una
integrazione [...] pari al 28 per cento della retribuzione", not owed "se
l'INPS non riconosce per qualsiasi motivo l'indennità".
Travel agencies, art. 412, pp. 265-266: "il cento per cento della normale
retribuzione per i primi tre giorni"; 75% to day 20, 100% after; c. 2: "Le
indennità a carico del datore di lavoro non sono dovute se l'INPS non
riconosce per qualsiasi motivo l'indennità".
Alpine refuges: no clause, so the indemnity of INPS alone.

Level 4 operaio, sick from Monday 2 to Tuesday 31 March 2026: three waiting
days, then 15 days Monday to Saturday to day 20 and 8 after.  The month is
1,660.69 on the table of the hotels, 1,652.69 on the one of the pubblici
esercizi and 1,649.33 on the one of the small firms: 63.8727, 63.5650 and
63.4358 a day over 26, and with the ratei 74.9440, 74.5829 and 74.4313.

- Hotels: 191.62 of waiting days; INPS 15 x 50% and 8 x 66.66% of 74.9440 =
  961.74; target 63.8727 x (15 x 75% + 8) = 1,229.55, less the INPS share
  grossed up by the worker's 9.757%, 1,065.72: 163.83.
- Pubblici esercizi: 190.70; 23 x 80% x 74.5829 = 1,372.33; no top-up.
- Beaches: 190.70; INPS 957.11; 23 x 28% x 63.5650 = 409.36.
- Travel agencies, gross, 1,640.69 a month: 63.1035 x 19.25 = 1,214.74, less
  the INPS share, 961.74 x 1,640.69 / 1,660.69 = 950.16: 264.58.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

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

pytestmark = pytest.mark.census("turismo-confesercenti")

_HOTELS = Decimal("1660.69")
_PUBLIC = Decimal("1652.69")
_SMALL = Decimal("1649.33")
_AGENCY = Decimal("1640.69")
_TEN_HOURS = OvertimeEvent(date(2026, 7, 14), Decimal(10), kind=OvertimeKind.WEEKDAY)


def _sick(
    subsector: str | None,
    month_pay: Decimal,
    *,
    first: date = date(2026, 3, 2),
    last: date = date(2026, 3, 31),
    recognised: bool | None = True,
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    base = InpsSicknessBase(
        theoretical_pay=month_pay, recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode(
        "s", first, last, inps_recognized=recognised, inps_base=base
    )
    return run(
        "regular",
        first.month,
        ccnl="turismo-confesercenti",
        events=(episode,),
        employment={"category": category},
        employer={"subsector": subsector},
    )


def _paid(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in result.pay_items
        if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
    }


@pytest.mark.parametrize(
    ("subsector", "month_pay", "paid"),
    [
        (None, _HOTELS, {"crnz": "191.62", "inps": "961.74", "intg": "163.83"}),
        ("pubblici_esercizi", _PUBLIC, {"crnz": "190.70", "inps": "1372.33"}),
        ("aziende_minori", _SMALL, {"crnz": "190.31", "inps": "1369.54"}),
        ("ristorazione_collettiva", _PUBLIC, {"crnz": "190.70", "inps": "1372.33"}),
        (
            "stabilimenti_balneari",
            _PUBLIC,
            {"crnz": "190.70", "inps": "957.11", "intg": "409.36"},
        ),
        (
            "stabilimenti_balneari_terza_quarta_categoria",
            _SMALL,
            {"crnz": "190.31", "inps": "955.16", "intg": "408.53"},
        ),
        (
            "alberghi_diurni",
            _PUBLIC,
            {"crnz": "190.70", "inps": "957.11", "intg": "409.36"},
        ),
        (
            "agenzie_viaggio",
            _AGENCY,
            {"crnz": "189.31", "inps": "950.16", "intg": "264.58"},
        ),
        ("rifugi_alpini", _HOTELS, {"inps": "961.74"}),
    ],
    ids=[
        "hotels",
        "public",
        "small",
        "catering",
        "beach",
        "small-beach",
        "day-hotel",
        "agency",
        "refuge",
    ],
)
def test_each_section_pays_its_own_sickness(
    subsector: str | None, month_pay: Decimal, paid: dict[str, str]
) -> None:
    """A recognised sickness of a month."""
    assert _paid(_sick(subsector, month_pay)) == paid


@pytest.mark.parametrize(
    ("subsector", "month_pay", "paid"),
    [
        (None, _HOTELS, {"crnz": "127.75"}),
        ("pubblici_esercizi", _PUBLIC, {"crnz": "190.70"}),
        ("stabilimenti_balneari", _PUBLIC, {"crnz": "190.70"}),
        ("alberghi_diurni", _PUBLIC, {"crnz": "190.70"}),
        ("agenzie_viaggio", _AGENCY, {}),
        ("rifugi_alpini", _HOTELS, {}),
    ],
    ids=["hotels", "public", "beach", "day-hotel", "agency", "refuge"],
)
def test_a_sickness_inps_denies(
    subsector: str | None, month_pay: Decimal, paid: dict[str, str]
) -> None:
    """The waiting days alone, two for the hotels and none for the agencies."""
    assert _paid(_sick(subsector, month_pay, recognised=False)) == paid


@pytest.mark.parametrize(
    ("subsector", "days", "waiting"),
    [
        (None, 3, "127.75"),
        (None, 4, "191.62"),
        ("pubblici_esercizi", 5, None),
        ("pubblici_esercizi", 6, "190.70"),
        ("stabilimenti_balneari", 3, "190.70"),
    ],
    ids=["hotels-3", "hotels-4", "public-5", "public-6", "beach-3"],
)
def test_the_waiting_days_by_length(
    subsector: str | None, days: int, waiting: str | None
) -> None:
    """Hotels: the first day past the third; pubblici esercizi: past the fifth."""
    month_pay = _HOTELS if subsector is None else _PUBLIC
    result = _sick(subsector, month_pay, last=date(2026, 3, 1 + days))
    assert _paid(result).get("crnz") == waiting


@pytest.mark.parametrize("recognised", [True, False], ids=["recognised", "denied"])
@pytest.mark.parametrize(
    ("subsector", "month_pay", "day"),
    [
        (None, "1695.69", "65.22"),
        ("pubblici_esercizi", "1692.69", "65.10"),
        ("stabilimenti_balneari", "1692.69", "65.10"),
        ("agenzie_viaggio", "1680.69", "64.64"),
        ("rifugi_alpini", "1695.69", "65.22"),
    ],
    ids=["hotels", "public", "beach", "agency", "refuge"],
)
def test_a_holiday_in_a_sickness_is_a_whole_day(
    subsector: str | None, month_pay: str, day: str, *, recognised: bool
) -> None:
    """Art. 134 c. 4: 8 December adds a day to an impiegato sick on the 9th too.

    The run with the holiday, from the 1st to the 8th, less the one that ends
    on the 7th: a day over 26, whoever pays it.
    """
    totals = [
        sum(
            (
                i.amount
                for i in _sick(
                    subsector,
                    Decimal(month_pay),
                    first=date(2026, 12, 1),
                    last=date(2026, 12, last),
                    recognised=recognised,
                ).pay_items
                if "_evt0_" in i.item_id and not i.item_id.endswith("_abs")
            ),
            Decimal(0),
        )
        for last in (7, 8)
    ]
    assert totals[1] - totals[0] == Decimal(day)


def test_the_fourth_of_october_in_a_denied_sickness_is_paid_once() -> None:
    """Art. 134 cc. 1 and 4: a Sunday of rest, and nothing else is owed.

    An agency owes no day of a sickness INPS denies; the holiday is still
    1,680.69 / 26 = 64.64, by the clause on the rest day alone.
    """
    result = _sick(
        "agenzie_viaggio",
        _AGENCY,
        first=date(2026, 10, 1),
        last=date(2026, 10, 10),
        recognised=False,
    )
    assert _paid(result) == {}
    holidays = [i for i in result.pay_items if i.item_id.startswith("sunday_holiday_")]
    assert [i.amount for i in holidays] == [Decimal("64.64")]


def test_a_beach_worker_is_paid_the_hour_over_190() -> None:
    """Arts. 356 and 357, p. 233: 44 hours for the "personale non impiegatizio".

    July 2026, ten hours of overtime at 30%: 1,692.69 x 1.30 / 190 x 10 =
    115.82; an impiegato over 172, 127.94.
    """
    paid = [
        amount(
            run(
                "regular",
                7,
                ccnl="turismo-confesercenti",
                events=(_TEN_HOURS,),
                employment={"category": category},
                employer={"subsector": "stabilimenti_balneari"},
            ),
            "_evt0",
        )
        for category in (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO)
    ]
    assert paid == [Decimal("115.82"), Decimal("127.94")]


def test_a_run_without_the_section_says_so() -> None:
    """The hotels' rule is paid, with a notice that names the other sections."""
    (notice,) = [
        i for i in _sick(None, _HOTELS).issues if i.code == "sickness_subsector_default"
    ]
    assert not notice.blocks
    assert "agenzie_viaggio" in notice.message
