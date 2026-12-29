"""Area Meccanica artigianato: part time, flexible weeks, bank, on call, piecework.

EBNA print of 2026, PDF pages.

- Art. 24 (p. 124): the supplementary hours "con la maggiorazione del 10%"; past the
  day agreed or the 40 hours as overtime; the elastic clauses 10% too.
- Art. 19: the flexible hours past the week at 10%, rested, the month unchanged.
- Art. 21 (pp. 116-117): the bank of the hours of overtime with their premiums, and
  "un'ulteriore quantita di ore [...] pari al 5%".
- Art. 31 (p. 167): 7.35 for sixteen hours on call and 13.65 for twenty-four; the work
  of a call apart.
- Art. 51 (p. 179): a profit of the piecework of at least 5% of the tabellare.
- Art. 63 (p. 194): the overtime is out of the TFR.

Level 4 in March 2026, hired in January 2020: 9.954566 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import (
    LeaveBucket,
    OvertimeEvent,
    OvertimeKind,
    PieceworkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    HALF_TIME,
    crafts_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_DAY = date(2026, 3, 12)
_K = OvertimeKind


@pytest.mark.parametrize(
    ("kind", "worker", "paid"),
    [
        (_K.SUPPLEMENTARY, HALF_TIME, "109.50"),
        (_K.ELASTIC_PLACEMENT, HALF_TIME, "9.95"),
        (_K.ELASTIC_INCREASE, HALF_TIME, "109.50"),
        (_K.WEEKDAY, HALF_TIME, "124.43"),
        (_K.MULTIWEEK, {}, "9.95"),
    ],
    ids=["supplementary", "moved", "added", "past-the-full-time", "flexible-week"],
)
def test_ten_hours_past_the_schedule(
    kind: OvertimeKind, worker: dict[str, Any], paid: str
) -> None:
    """10 x 9.954566: with 10%, the 10% alone, or with the 25% of the overtime."""
    result = crafts_run(OvertimeEvent(_DAY, Decimal(10), kind=kind), **worker)

    assert posted(result)["evt0"] == Decimal(paid)


@pytest.mark.parametrize(
    ("sector", "role", "paid"),
    [
        ("metalmeccanica", "maneggio_denaro", "124.43"),
        ("orafi", "maneggio_denaro", "124.82"),
        ("odontotecnica", "maneggio_denaro", "118.75"),
        ("restauro", "tecnico_restauro_senior", "136.47"),
    ],
)
def test_no_allowance_in_the_hour_of_the_overtime(
    sector: str, role: str, paid: str
) -> None:
    """Art. 28 (p. 147): the tabellare, the superminimi and the scatti alone.

    Ten hours at 25% on 1656.98, 1660.64, 1584.00 and 1823.55, with three scatti of
    21.72, 22.31, 19.84 and 21.72, over 173.
    """
    event = OvertimeEvent(_DAY, Decimal(10), kind=_K.WEEKDAY)
    result = crafts_run(event, sector=sector, roles=frozenset({role}))

    assert posted(result)["evt0"] == Decimal(paid)


@pytest.mark.parametrize(
    ("kind", "banked"),
    [(_K.WEEKDAY, "10.5"), (_K.NIGHT, "13.02"), (_K.HOLIDAY, "12.18")],
    ids=["weekday", "night", "holiday"],
)
def test_the_overtime_put_in_the_bank(kind: OvertimeKind, banked: str) -> None:
    """8 x 1.25, 1.55 or 1.45, and 5% more; nothing paid in the month."""
    result = crafts_run(OvertimeEvent(_DAY, Decimal(8), kind=kind, banked=True))

    assert result.period_gross == Decimal("1722.14")
    assert [
        b.residual
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.BANCA_ORE
    ] == [Decimal(banked)]


@pytest.mark.parametrize(
    ("kind", "quantity", "paid"),
    [
        (StandbyKind.WORKED_DAY, 1, "7.35"),
        (StandbyKind.REST_DAY, 1, "13.65"),
        (StandbyKind.HOLIDAY, 1, "13.65"),
        (StandbyKind.WEEK, 1, "44.10"),
        (StandbyKind.WEEK_HOLIDAY, 1, "50.40"),
        (StandbyKind.WEEK_HOLIDAY_REST_DAY, 1, "56.70"),
        (StandbyKind.HOURS, 8, "3.68"),
    ],
)
def test_the_hours_on_call(kind: StandbyKind, quantity: int, paid: str) -> None:
    """The week is six days of 7.35, or with one and two days of 13.65."""
    result = crafts_run(StandbyEvent(_DAY, kind, Decimal(quantity)))

    assert posted(result)["evt0"] == Decimal(paid)


def test_the_work_of_a_call_is_paid_apart() -> None:
    """7.35 and 2 x 9.954566 x 1.25 = 24.89."""
    result = posted(
        crafts_run(
            StandbyEvent(_DAY, StandbyKind.WORKED_DAY, Decimal(1)),
            OvertimeEvent(_DAY, Decimal(2)),
        )
    )

    assert (result["evt0"], result["evt1"]) == (Decimal("7.35"), Decimal("24.89"))


@pytest.mark.parametrize(
    ("earned", "added"), [("20", "27.89"), ("60", None)], ids=["below", "above"]
)
def test_the_least_profit_of_the_piecework(earned: str, added: str | None) -> None:
    """100 hours x 1,656.98 / 173 x 5% = 47.89."""
    result = posted(crafts_run(PieceworkEvent(_DAY, Decimal(100), Decimal(earned))))

    assert result["evt0_piecework"] == Decimal(earned)
    assert result.get("evt0_piecework_minimum") == (
        None if added is None else Decimal(added)
    )


def _tfr(result: PeriodResult) -> Decimal:
    return next(
        Decimal(d.inputs["base"]) for d in result.decisions if d.capability == "tfr"
    )


def test_the_tfr_leaves_the_overtime_out() -> None:
    """1,722.14 is the base with and without eight hours of overtime."""
    overtime = OvertimeEvent(_DAY, Decimal(8), non_occasional=True)

    assert _tfr(crafts_run(overtime)) == _tfr(crafts_run()) == Decimal("1722.14")


def test_the_overtime_of_uneven_weeks() -> None:
    """Art. 18 (p. 107): overtime is "il superamento dell'orario ... pattuito" alone.

    Days of nine hours agreed in the firm: the ninth is in the month and the caller
    states the two past the nine, 2 x 9.954566 x 1.25.
    """
    past = OvertimeEvent(_DAY, Decimal(2))

    assert crafts_run().period_gross == Decimal("1722.14")
    assert posted(crafts_run(past))["evt0"] == Decimal("24.89")


@pytest.mark.parametrize("kind", [_K.WEEKDAY, _K.SUNDAY, _K.REST_DAY, _K.NIGHT_SUNDAY])
def test_the_quadri_have_no_overtime_pay(kind: OvertimeKind) -> None:
    """Art. 22 (p. 120): "sono esclusi i lavoratori con funzioni direttive"."""
    worker: dict[str, Any] = {"level": "1Q", "category": WorkerCategory.QUADRO}
    hours = OvertimeEvent(_DAY, Decimal(4), kind=kind)

    assert crafts_run(hours, **worker).period_gross == crafts_run(**worker).period_gross
