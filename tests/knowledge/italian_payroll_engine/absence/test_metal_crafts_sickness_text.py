"""Area Meccanica artigianato: the illness of the operai and of the impiegati.

EBNA print of 2026, PDF pages.

- Art. 58 (pp. 189-190): the operai have the whole net pay from the fourth day, from
  the first when the illness lasts more than seven days, "per la durata massima di 150
  giorni".
- Art. 65 (p. 199): the impiegati up to five years the whole pay for two months and
  half for four, past five years three and five.
- Art. 27 point 17: the apprentices as the operai and the impiegati.

Level 4 in March 2026, hired in January 2020: 1,722.14 a month, a day of eight hours
79.6365; INPS at 50% from the fourth day, its net x 1 / 0.9066
(1 - 0.0919 INPS - 0.0015 FSBA for 10 employees).  From Monday 9 March:

- to the 15th, seven days: five working days, 398.19; INPS two, 79.64; the firm 159.27
  - 79.63 / 0.9066 = 71.44 (the daily INPS amount is truncated before gross-up);
- to the 16th, eight days: six, 477.82; the waiting days 238.91; INPS three, 119.46;
  the firm 238.91 - 119.46 / 0.9066 = 107.14.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_IMPIEGATO = WorkerCategory.IMPIEGATO


def _ill(first: date, last: date, *, month: int, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return crafts_run(sickness_episode("s", first, last), month=month, **worker)


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        name.removeprefix("evt0_"): amount
        for name, amount in posted(result).items()
        if name.startswith("evt0_")
    }


def _month(result: PeriodResult) -> Decimal:
    found, ill = posted(result), _paid(result)
    paid = sum((v for k, v in ill.items() if k != "abs"), Decimal(0))
    return found["base_salary"] + found["seniority"] - ill["abs"] + paid


@pytest.mark.parametrize(
    ("last", "paid"),
    [
        (15, {"abs": "398.19", "inps": "79.64", "intg": "71.44"}),
        (
            16,
            {"abs": "477.82", "crnz": "238.91", "inps": "119.46", "intg": "107.14"},
        ),
    ],
    ids=["seven-days", "eight-days"],
)
def test_an_illness_of_an_operaio(last: int, paid: dict[str, str]) -> None:
    """The waiting days only past the seventh day."""
    result = _ill(date(2026, 3, 9), date(2026, 3, last), month=3)

    assert _paid(result) == {k: Decimal(v) for k, v in paid.items()}


def test_the_firm_pays_an_operaio_for_150_days() -> None:
    """From 5 January the 150th day is 3 June; Thursday the 4th has INPS alone.

    Three days come off, then a fourth: 306.49 of the minimum and 12.05.
    """
    whole, longer = (
        _paid(_ill(date(2026, 1, 5), date(2026, 6, day), month=6)) for day in (3, 4)
    )

    assert longer["intg"] == whole["intg"]
    assert (whole["abs"], longer["abs"]) == (Decimal("238.91"), Decimal("318.54"))


_FOUR_YEARS = EmploymentPeriod(date(2023, 1, 1))


@pytest.mark.parametrize(
    ("worker", "month", "gross"),
    [
        ({"employment_period": _FOUR_YEARS}, 1, "1653.70"),
        ({"employment_period": _FOUR_YEARS}, 2, "1653.70"),
        ({"employment_period": _FOUR_YEARS}, 3, "839.35"),
        ({"employment_period": _FOUR_YEARS}, 4, "839.35"),
        ({}, 3, "1722.14"),
        ({}, 4, "861.07"),
        ({}, 7, "861.07"),
    ],
)
def test_an_impiegato_ill_from_january(
    worker: dict[str, Any], month: int, gross: str
) -> None:
    """Two whole months of 1,631.98 + 21.72, then half of 1,678.70.

    Three whole months past five years, the third at 1,722.14.
    """
    result = _ill(
        date(2026, 1, 1),
        date(2026, 7, 31),
        month=month,
        category=_IMPIEGATO,
        **worker,
    )

    assert _month(result) == Decimal(gross)


def test_an_impiegato_has_the_whole_pay_from_the_first_day() -> None:
    """Five days off and five paid, 398.19, with no INPS."""
    result = _ill(date(2026, 3, 9), date(2026, 3, 13), month=3, category=_IMPIEGATO)

    assert _month(result) == Decimal("1722.14")


def test_the_illness_of_an_apprentice() -> None:
    """Ten days at 78%: 1,292.44 a month, 59.7661 a day, worker rate 5.84%.

    Three waiting days 179.30; five of INPS 149.42; the contribution divisor
    is 1 - 0.0584 INPS - 0.0015 FSBA = 0.9401. The five days' gross
    entitlement is 298.83; 298.83 - 149.42 / 0.9401 = 139.89.
    """
    result = _ill(
        date(2026, 3, 9),
        date(2026, 3, 18),
        month=3,
        contract_type=Apprentice(months_elapsed=20, track="operai"),
        employment_period=EmploymentPeriod(date(2024, 7, 1)),
    )

    assert _paid(result) == {
        "abs": Decimal("478.13"),
        "crnz": Decimal("179.30"),
        "inps": Decimal("149.42"),
        "intg": Decimal("139.89"),
    }


@pytest.mark.parametrize(
    ("category", "first", "ended"),
    [
        (WorkerCategory.OPERAIO, date(2025, 7, 1), False),
        (WorkerCategory.OPERAIO, date(2025, 6, 30), True),
        (_IMPIEGATO, date(2025, 8, 4), False),
        (_IMPIEGATO, date(2025, 8, 3), True),
    ],
)
def test_how_long_the_place_is_kept(
    category: WorkerCategory, first: date, *, ended: bool
) -> None:
    """Up to 31 March 2026: 274 days of an operaio, 240 of an impiegato."""
    result = _ill(first, date(2026, 3, 31), month=3, category=category)

    assert ("sickness_beyond_comporto" in {i.code for i in result.issues}) is ended


@pytest.mark.parametrize(
    ("patron", "waiting", "top_up"),
    [("06-24", "79.63", "71.44"), ("07-10", None, "71.44")],
    ids=["06-24-79.63-71.58", "07-10-None-71.58"],
)
def test_the_patron_saint_in_an_illness(
    patron: str, waiting: str | None, top_up: str
) -> None:
    """Art. 18 bis (p. 109): Wednesday 24 June among five days ill, paid whole.

    The third day has no INPS nor top-up in an illness of seven days or less: the
    firm brings that day alone to "la retribuzione normale". For the other
    two days, 159.27 - 79.63 / (1 - 0.0919 - 0.0015 FSBA) = 71.44.
    """
    result = _ill(
        date(2026, 6, 22),
        date(2026, 6, 26),
        month=6,
        firm={"patron_saint_day": patron},
    )
    paid = _paid(result)

    assert paid.get("crnz") == (Decimal(waiting) if waiting else None)
    assert (paid["abs"], paid["intg"]) == (Decimal("398.19"), Decimal(top_up))


def test_an_illness_on_the_power_lines() -> None:
    """Art. 30 point XI (p. 161): the 30% of the minimum goes on in an illness.

    Five days are 40 / 173 of 1,722.14 + 497.09 = 513.12 and INPS pays half of two,
    205.25 / 2.
    """
    ill = _ill(
        date(2026, 3, 9), date(2026, 3, 13), month=3, roles=frozenset({"stesura_linee"})
    )
    paid = _paid(ill)

    assert (paid["abs"], paid["inps"]) == (Decimal("513.12"), Decimal("102.63"))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, _IMPIEGATO])
def test_the_thirteenth_goes_on_in_an_illness(category: WorkerCategory) -> None:
    """Arts. 29 bis (p. 155) and 65 (p. 200): the third twelfth, all March ill."""
    ill = _ill(date(2026, 3, 1), date(2026, 3, 31), month=3, category=category)

    assert [m.months for m in ill.extra_months] == [Decimal(3)]
