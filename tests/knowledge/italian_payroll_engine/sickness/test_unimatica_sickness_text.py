"""Informatica PMI (Unimatica): the sick days that count, and their pay.

Agreement of 9 July 2018, pp. 75-76: 12 months of comporto and the whole pay
to day 180, then half for six months, over the 36 months before each day.
"Nel computo dei limiti [...] non saranno conteggiate: le assenze dovute a
ricovero ospedaliero [...] i periodi di assenza continuativa superiori ad un
mese, entro il limite complessivo di 90 giorni.  I periodi di assenza non
superiori a 3 giorni vengono computati in misura doppia [...] Sono fatti salvi
i primi 4 eventi".  P. 21: a fixed term keeps the job "un quarto della durata
del contratto".  P. 40: an apprentice, 15 months.

Level 5, hired in 2020: 2,105.47 a month, a day of work 7.8 / 169 = 97.175.
An impiegato of industry has no INPS sick pay, so the firm pays every day.  The
illness of Monday 8 June 2026 to Tuesday 30 has 23 days, 17 of work:

- after 157 days in twelve absences, six of them of three days: the fifth and
  the sixth short one add 6, so 163.  Days up to 24 June are within 180: 13 of
  work whole and 4 half, 1,263.28 + 194.35 = 1,457.63;
- after one illness of 200 days: 110 count, all whole, 1,651.98; the same days
  in eight absences of 25 count all: half, 145.77 + 680.23; in hospital none: whole;
- a fixed term of 12 months keeps the job 90 days: after 80, ten more, 8 of
  work: 291.53 + 485.88 = 777.41.  The waiting days are a line of their own.

Renewal of 8 April 2025, p. 7: for a certified disability the comporto "è aumentato
di 90 giorni.  Durante tale ulteriore periodo [...] non decorrerà la retribuzione e
l'anzianità in riferimento ad ogni [istituto]" (the page prints "istituito").  After
364 days in thirteen illnesses of 28 the first of the 23 is the last of the twelve
months, at half pay: 48.59.  The others are unpaid either way, beyond the comporto
for the one and within the added days for the other.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import FixedTerm
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

_ID = "informatica-pmi-unimatica"
_FULL = (39, 39)

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def _episode(first: date, days: int, *, hospital: bool = False) -> SicknessEpisode:
    last = first + timedelta(days=days - 1)
    return SicknessEpisode(
        f"e{first.isoformat()}",
        first,
        last,
        hospital_stays=((first, last),) if hospital else (),
        serious_illness=False,
        excluded_comporto_days=(),
    )


def _earlier(*lengths: int, hospital: bool = False) -> tuple[SicknessEpisode, ...]:
    found: list[SicknessEpisode] = []
    first = date(2024, 3, 4)
    for days in lengths:
        found.append(_episode(first, days, hospital=hospital))
        first += timedelta(days=days + 20)
    return tuple(found)


def _paid(
    earlier: tuple[SicknessEpisode, ...], fixed_term: FixedTerm | None = None
) -> Decimal:
    result = run(
        6,
        _episode(date(2026, 6, 8), 23),
        ccnl=_ID,
        level="5",
        category=IMPIEGATO,
        hired=date(2020, 1, 1),
        week=_FULL,
        earlier=earlier,
        fixed_term=fixed_term,
    )
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.endswith(("_evt0_intg", "_evt0_crnz"))
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("earlier", "expected"),
    [
        pytest.param(
            _earlier(20, 20, 20, 20, 3, 3, 3, 3, 3, 3, 30, 29),
            "1457.63",
            id="short-absences",
        ),
        pytest.param(_earlier(200), "1651.98", id="one-long-illness"),
        pytest.param(_earlier(*[25] * 8), "826.00", id="eight-illnesses"),
        pytest.param(_earlier(*[25] * 8, hospital=True), "1651.98", id="in-hospital"),
    ],
)
def test_the_days_that_count_set_the_pay(
    earlier: tuple[SicknessEpisode, ...], expected: str
) -> None:
    """Half the pay after 180 days counted, not after 180 days of sickness."""
    assert _paid(earlier) == Decimal(expected)


def test_a_fixed_term_keeps_the_job_a_quarter_of_the_contract() -> None:
    """The pay of the firm stops with the comporto, after 90 days."""
    term = FixedTerm(planned_months=12)

    assert _paid(_earlier(20, 20, 20, 20), term) == Decimal("777.41")


def test_an_apprentice_has_fifteen_months() -> None:
    """The same pay as the others, 456 days and not 365."""
    work = load_ccnl(_ID).work_rules
    assert work is not None
    general, own = work.sickness_rules, work.apprentice_sickness_rules
    assert general is not None
    assert own is not None
    assert general.cumulation is not None
    assert own.cumulation is not None

    assert [b.comporto_days for b in own.cumulation.bands] == [456]
    assert [b.comporto_days for b in general.cumulation.bands] == [365]
    assert own.cumulation.short_doubled == general.cumulation.short_doubled


@pytest.mark.parametrize(
    ("roles", "issue"),
    [
        (frozenset[str](), "sickness_beyond_comporto"),
        (
            frozenset({"certified_disability"}),
            "sickness_disability_accrual_not_stopped",
        ),
    ],
    ids=["past-the-comporto", "disability"],
)
def test_the_90_days_of_a_disability(roles: frozenset[str], issue: str) -> None:
    """No pay in both cases; the job is kept only with the disability."""
    result = run(
        6,
        _episode(date(2026, 6, 8), 23),
        ccnl=_ID,
        level="5",
        category=IMPIEGATO,
        hired=date(2020, 1, 1),
        week=_FULL,
        roles=roles,
        earlier=_earlier(*[28] * 13),
    )
    paid = [
        i.amount for i in result.pay_items if i.item_id.endswith(("_crnz", "_intg"))
    ]
    assert paid == [Decimal("48.59")]
    found = {i.code for i in result.issues}
    assert issue in found
    assert len(found & {"sickness_beyond_comporto", issue}) == 1
