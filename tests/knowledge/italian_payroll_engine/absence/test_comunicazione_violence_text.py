"""Area comunicazione: the month the firm adds to the leave from gender violence.

Renewal of 18 November 2024, p. 14: "ulteriori 3 mesi di aspettativa.  Durante
quest'ultimo periodo per 1 mese il dipendente/la dipendente ha diritto ad una
indennità erogata dall'azienda, pari al 30% della retribuzione tabellare.  L'indennità
[...] non ha effetti sugli istituti indiretti e differiti."

Level 4 from March 2026, 1,808.56 a month: 542.57 at 30%.  The ninety days of INPS
ended on 31 July, so the month runs from Monday 3 August to 2 September.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import GenderViolenceLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_FIRST = date(2026, 8, 3)


def _leave(
    first: date,
    last: date,
    month: int,
    *,
    taken: int = 90,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    span = (first + timedelta(days=n) for n in range((last - first).days + 1))
    event = GenderViolenceLeaveEvent(
        days=tuple(day for day in span if day.weekday() <= 4),
        days_taken_before=Decimal(taken),
    )
    return artisan(event, month=month, **worker)


def _event(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("month", "taken", "paid"),
    [(8, "1808.56", "542.57"), (9, "139.12", "41.74")],
    ids=["august", "1-and-2-september"],
)
def test_one_month_at_thirty_per_cent(
    month: int, taken: str, paid: str, category: WorkerCategory
) -> None:
    """A whole month is the month, two days are 2 / 26 of it."""
    result = _leave(_FIRST, date(2026, 9, 2), month, category=category)

    assert _event(result) == {"abs": Decimal(taken), "own": Decimal(paid)}


def test_a_month_across_two_is_a_month() -> None:
    """12 October to 11 November: 17 and 9 twenty-sixths, the Saturdays inside too.

    1,808.56 a month in October and 1,848.56 from November: 1,182.52 and 639.89.
    """
    first, last = date(2026, 10, 12), date(2026, 11, 11)
    october, november = (_event(_leave(first, last, month)) for month in (10, 11))

    assert october == {"abs": Decimal("1182.52"), "own": Decimal("354.76")}
    assert november == {"abs": Decimal("639.89"), "own": Decimal("191.97")}


def test_the_month_in_which_the_ninety_days_end() -> None:
    """1 to 9 October seven days of INPS, then 12 to 30 October of the firm.

    15 days and the Saturdays 17 and 24, 17 / 26 of 1,808.56 at 30%; with the
    seven of INPS 24 / 26 are deducted.  Without the Saturdays 22 were, and
    313.02 was paid.
    """
    result = _event(_leave(date(2026, 10, 1), date(2026, 10, 30), 10, taken=83))

    assert result["abs"] == Decimal("1669.44")
    assert result["own"] == Decimal("354.76")


def test_the_increments_are_left_out_of_the_thirty_per_cent() -> None:
    """Of the minimo alone: the same 542.57 after eleven years."""
    result = _leave(_FIRST, date(2026, 8, 31), 8, hired=date(2015, 1, 1))

    assert _event(result)["own"] == Decimal("542.57")
    assert _event(result)["abs"] > Decimal("1808.56")


def test_the_month_has_no_effect_on_the_rest() -> None:
    """No TFR and no ferie in August; the thirteenth stays at seven months."""
    result = _leave(_FIRST, date(2026, 8, 31), 8)

    assert amounts(result, "tfr") == [Decimal(0)]
    assert {b.accrued for b in result.leave_balances} == {Decimal(0)}
    assert [m.months for m in result.extra_months] == [Decimal(7)]


def test_the_day_after_the_month_no_one_pays() -> None:
    """3 September: the second and the third month are without pay."""
    with pytest.raises(InvalidInputError, match="no one pays it") as raised:
        _leave(_FIRST, date(2026, 9, 3), 9)
    assert raised.value.field == "GenderViolenceLeaveEvent.days"
