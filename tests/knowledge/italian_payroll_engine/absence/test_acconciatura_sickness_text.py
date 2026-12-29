"""Acconciatura: the illness, and how long the place is kept.

- Art. 31 of the renewal of 8 September 2014 (PDF p. 7): over 8 days, 100% of the net
  pay "a partire dal 1º giorno e fino al 180º giorno"; 8 days or fewer, "a partire
  dal 4º giorno".  The place is kept 9 months to five years of seniority, 12 after, in
  24 months; with a serious illness 12 months more (p. 8).
- Art. 25 point 13 of the renewal of 20 May 2024 (pp. 8-9): the apprentices have the
  treatment of the operai and of the impiegati.
- Art. 20 of the CCNL of 3 October 2011 (p. 26): a vertical part time keeps the place
  for "la metà delle giornate lavorative concordate [...] in un anno solare".

By hand, level 3 with three increments, 1,495.25 a month, a day of 8 hours 69.1445.
Illness from Monday 9 March 2026, INPS at 50% from the fourth day, the net of a day
of INPS x 1 / 0.9056 (1 - 0.0919 INPS - 0.0025 FSBA, 20 employees):

- to the 16th, eight days: six working days come off, 414.87; INPS three, 103.72; the
  firm 207.43 - 103.72 / 0.9056 = 92.90;
- to the 17th, nine days: seven, 484.02 by its elements; the waiting days 207.44; INPS
  four, 138.29; the firm 276.58 - 138.29 / 0.9056 = 123.87.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from italian_payroll_engine.sickness.comporto.models import window_of
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"


def _ill(last: date, *, first: date = date(2026, 3, 9), **worker: Any) -> PeriodResult:  # noqa: ANN401
    fields: dict[str, Any] = {
        "level_code": "3",
        "category": WorkerCategory.OPERAIO,
    } | worker
    return commercio_run(
        sickness_episode("s", first, last), month=last.month, ccnl_id=_ID, **fields
    )


def _days(first: date, count: int) -> tuple[date, ...]:
    return tuple(first + timedelta(days=n) for n in range(count))


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize(
    ("last", "worker", "paid"),
    [
        (16, {}, {"abs": "414.87", "inps": "103.72", "intg": "92.90"}),
        (
            17,
            {},
            {"abs": "484.02", "crnz": "207.44", "inps": "138.29", "intg": "123.87"},
        ),
        (
            16,
            {"level_code": "2", "category": WorkerCategory.IMPIEGATO},
            {"abs": "437.68", "intg": "218.84"},
        ),
    ],
    ids=["eight-days", "nine-days", "impiegato-eight-days"],
)
def test_an_illness_of_march(
    last: int, worker: dict[str, Any], paid: dict[str, str]
) -> None:
    """An impiegato has no INPS: three days of 1,577.46 / 173 x 8 = 72.9461."""
    found = _items(_ill(date(2026, 3, last), **worker))

    assert found == {k: Decimal(v) for k, v in paid.items()}


def test_the_illness_of_an_apprentice() -> None:
    """Nine days at 78%, 1,148.16 a month, 53.0941 a day, worker rate 5.84%.

    Three waiting days 159.28; four days of INPS 106.19; the firm 212.38 - 106.19 /
    0.9391 = 99.30 (1 - 0.0584 INPS - 0.0025 FSBA).
    """
    found = _items(
        _ill(
            date(2026, 3, 17),
            employment_period=EmploymentPeriod(date(2024, 7, 1)),
            contract_type=Apprentice(months_elapsed=20, track="gruppo_1"),
        )
    )

    assert found == {
        "abs": Decimal("371.66"),
        "crnz": Decimal("159.28"),
        "inps": Decimal("106.19"),
        "intg": Decimal("99.30"),
    }


def test_the_firm_pays_to_the_hundred_and_eightieth_day() -> None:
    """From 1 January the 180th day is 29 June; 30 June is a day of no pay.

    21 days of 8 hours come off to the 29th, 1,452.04; with the 30th the whole month.
    """
    whole, short = (
        _items(_ill(date(2026, 6, day), first=date(2026, 1, 1))) for day in (29, 30)
    )

    assert short["intg"] == whole["intg"]
    assert (whole["abs"], short["abs"]) == (Decimal("1452.04"), Decimal("1495.25"))


@pytest.mark.parametrize(
    ("months", "days", "serious"), [(59, 274, 639), (60, 365, 730)]
)
def test_the_months_the_place_is_kept(months: int, days: int, serious: int) -> None:
    """9 and 12 months in 24, 365 days more, half the days of a vertical part time."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    window = window_of(work.sickness_rules.comporto_windows, months)

    assert window is not None
    assert window.window_months == 24
    assert (window.comporto_days, window.serious_comporto_days) == (days, serious)
    assert window.vertical_agreed_share == Decimal("0.5")


@pytest.mark.parametrize(
    ("facts", "ended"),
    [
        ({}, True),
        ({"serious_illness": True}, False),
        ({"excluded_comporto_days": _days(date(2025, 1, 1), 455)}, False),
        ({"excluded_comporto_days": _days(date(2025, 1, 1), 89)}, True),
        ({"excluded_comporto_days": _days(date(2025, 1, 1), 90)}, False),
    ],
    ids=["ordinary", "serious", "tuberculosis", "365-counted-plus-1", "365-counted"],
)
def test_an_illness_of_455_days(facts: dict[str, Any], *, ended: bool) -> None:
    """From 1 January 2025 to 31 March 2026, five years of service at the start.

    Past the 365 days, within the 730 of a serious illness; tuberculosis is out of the
    count (art. 50, "fino a diciotto mesi").  The month accrues in every case.
    """
    episode = replace(
        sickness_episode("s", date(2025, 1, 1), date(2026, 3, 31)), **facts
    )
    result = commercio_run(
        episode, ccnl_id=_ID, level_code="3", category=WorkerCategory.OPERAIO
    )

    assert ("sickness_beyond_comporto" in {i.code for i in result.issues}) is ended
    assert [m.months for m in result.extra_months] == [Decimal(3)]
    assert amounts(result, "tfr") == [Decimal("110.76")]
