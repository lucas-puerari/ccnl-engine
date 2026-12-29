"""Area comunicazione arts. 62 and 69: the sickness.

Signed text of 2018, PDF p. 52: "una integrazione [...] fino al raggiungimento
della paga globale di fatto. Questo dal 4º al 180º giorno. Se la malattia [...]
hanno una durata certificata superiore ai 6 giorni, il trattamento economico di
cui al 1° comma decorre dal 1º giorno".  Art. 59, same page: on a holiday "fino a
raggiungere la retribuzione che per detta festività l'operaio avrebbe percepito".

Art. 69 (renewal of 2024, p. 18), impiegati: "fino al 100% della retribuzione per 6
mesi", and over six years of service "della metà di essa per altri 4 mesi".

Level 4, March 2026: a day is 1,808.56 / 26 = 69.56; INPS pays half of it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_SINCE_2025 = EmploymentPeriod(date(2025, 1, 1), None)
_BASE = InpsSicknessBase(Decimal("1808.56"), Decimal(0))


@pytest.mark.parametrize(
    ("first", "last", "paid"),
    [
        (date(2026, 3, 9), date(2026, 3, 11), {"abs": "208.68"}),
        (
            date(2026, 3, 9),
            date(2026, 3, 14),
            {"abs": "417.36", "inps": "104.34", "intg": "104.34"},
        ),
        (
            date(2026, 3, 9),
            date(2026, 3, 15),
            {"abs": "417.36", "crnz": "208.68", "inps": "104.34", "intg": "104.34"},
        ),
        (
            date(2026, 3, 9),
            date(2026, 3, 20),
            {"abs": "765.16", "crnz": "208.68", "inps": "278.24", "intg": "278.24"},
        ),
        (date(2026, 4, 23), date(2026, 4, 25), {"abs": "208.68", "crnz": "69.56"}),
    ],
    ids=["three-days", "six-days", "seven-days", "twelve-days", "25-april"],
)
def test_the_sickness_of_an_operaio(
    first: date, last: date, paid: dict[str, str]
) -> None:
    """The first three days are paid from a sickness of seven; a holiday always."""
    result = commercio_run(
        sickness_episode("s", first, last, None, _BASE),
        month=first.month,
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
    )

    found = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert found == {k: Decimal(v) for k, v in paid.items()}


def test_nothing_past_the_180th_day() -> None:
    """From 1 August 2025 all of March 2026 is past it: INPS alone pays."""
    result = commercio_run(
        sickness_episode("s", date(2025, 8, 1), date(2026, 3, 31), None, _BASE),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
    )

    names = {i.item_id.rsplit("_", 1)[-1] for i in result.pay_items}
    assert "inps" in names
    assert not names & {"intg", "crnz"}


@pytest.mark.parametrize(
    ("hired", "first", "topped"),
    [
        (2025, date(2026, 1, 5), "1808.56"),
        (2025, date(2025, 10, 1), "1808.56"),
        (2025, date(2025, 8, 1), None),
        (2015, date(2025, 10, 1), "1871.81"),
        (2015, date(2025, 8, 1), "935.91"),
        (2015, date(2025, 5, 15), "431.96"),
    ],
    ids=[
        "third-month",
        "sixth-month",
        "eighth-month",
        "sixth-month-over-six-years",
        "eighth-month-over-six-years",
        "end-of-the-tenth-month",
    ],
)
def test_the_sickness_of_an_impiegato(
    hired: int, first: date, topped: str | None
) -> None:
    """INPS pays no impiegato of an artisan firm: the firm pays all of it.

    With the five increments of ten years, 63.25, the month is 1,871.81; half of
    it is 935.91, and half of twelve days, to 14 March, 431.96.  The text has no
    clause on hospital stays, so a stay leaves none of them in doubt.
    """
    result = commercio_run(
        sickness_episode("s", first, date(2026, 3, 31), None, _BASE),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(hired, 1, 1), None),
    )

    found = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    assert found == ([] if topped is None else [Decimal(topped)])
    assert "sickness_hospital_stay_not_modelled" not in {i.code for i in result.issues}


def test_an_impiegato_in_probation_has_no_sick_pay() -> None:
    """Art. 69: "all'impiegato non in prova"."""
    result = commercio_run(
        sickness_episode("s", date(2026, 3, 9), date(2026, 3, 20), None, _BASE),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2026, 2, 1), None, probation_until=date(2026, 4, 30)
        ),
    )

    assert not [i for i in result.pay_items if i.item_id.endswith(("_intg", "_crnz"))]


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("roles", "past"),
    [(frozenset(), True), (frozenset({"certified_disability"}), False)],
    ids=["twelve-months", "ninety-days-more"],
)
def test_the_place_kept_in_the_thirteenth_month(
    category: WorkerCategory, roles: frozenset[str], *, past: bool
) -> None:
    """Art. 43: twelve months; renewal of 2024, p. 17: 90 days more if disabled."""
    result = commercio_run(
        sickness_episode("s", date(2025, 3, 1), date(2026, 3, 31), None, _BASE),
        ccnl_id=_CCNL,
        level_code="4",
        category=category,
        employment_period=EmploymentPeriod(date(2015, 1, 1), None),
        roles=roles,
    )

    assert ("sickness_beyond_comporto" in {i.code for i in result.issues}) is past
