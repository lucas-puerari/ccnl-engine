"""Acconciatura ed estetica art. 13: the category each level admits (2024 text).

Agreement of 20 May 2024: level 1 has the hairdressers "in possesso
dell'abilitazione professionale" and the workers "con mansioni impiegatizie di
concetto" (p. 10); level 2 the hairdressers "in possesso di qualifica", "gli
impiegati con mansioni amministrative" and "il cassiere" (p. 11); level 3 those
who assist them and, in the tattoo and grooming firms, the "attività di
segreteria" (pp. 15-16); level 4 the learners and the cleaning staff.

The Responsabile Tecnico has 100 euro a month for thirteen months, at level 1
alone (pp. 11 and 12).

INPS insures the operai of the craft firms against sickness and not the
impiegati: circ. 136/2007, allegato 2 (PDF p. 14), for CSC 4.XX.XX, the code of
the salons and beauty institutes being 4.18.01.  March 2026, contributions on
1,728 at level 1 and 1,577 at level 2: the 2.22% for sickness is 38.36 and
35.01.  Ill from 9 to 20 March, on a February of 1,800.00 paid for 24 days: a
day is 1,800 / 24 and, for the 13th, 1,800 / 12 / 25, 81.00; INPS pays 50% on
the eight weekdays from 12 March, 324.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_CCNL = "acconciatura-estetica-confartigianato"
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def test_the_category_of_each_level() -> None:
    """Fixed at level 4 alone."""
    fixed = {lv.code: lv.category for lv in load_ccnl(_CCNL).levels}

    assert fixed == {**dict.fromkeys(("1", "2", "3")), "4": _OPERAIO}


@pytest.mark.parametrize(
    ("level", "operaio", "impiegato"),
    [("1", "478.31", "439.95"), ("2", "436.51", "401.50")],
)
def test_the_employer_contributions_of_a_month(
    level: str, operaio: str, impiegato: str
) -> None:
    """The operaio has the 2.22% for sickness, the impiegato does not."""
    paid = [
        amounts(
            commercio_run(ccnl_id=_CCNL, level_code=level, category=category),
            "inps_employer",
        )
        for category in (_OPERAIO, _IMPIEGATO)
    ]

    assert paid == [[Decimal(operaio)], [Decimal(impiegato)]]


@pytest.mark.parametrize(
    ("category", "inps", "stopped"),
    [(_OPERAIO, ["324.00"], False), (_IMPIEGATO, [], False), (None, [], True)],
    ids=["operaio", "impiegato", "not-stated"],
)
def test_the_illness_of_a_hairdresser_of_level_one(
    category: WorkerCategory | None, inps: list[str], *, stopped: bool
) -> None:
    """INPS pays the operaio alone; a category not stated stops the payslip."""
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1800.00"), recurring_annual=Decimal(0), paid_days=24
    )
    result = commercio_run(
        SicknessEpisode("illness", date(2026, 3, 9), date(2026, 3, 20), inps_base=base),
        ccnl_id=_CCNL,
        level_code="1",
        category=category,
    )
    blockers = {i.code for i in result.issues if i.blocks}

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal(a) for a in inps]
    assert ("sickness_inps_cover_unknown" in blockers) is stopped


@pytest.mark.parametrize(("level", "more"), [("1", "100.00"), ("2", "0.00")])
@pytest.mark.parametrize(
    "run", [None, PayrollRun.thirteenth(2026, 12)], ids=["month", "thirteenth"]
)
def test_the_allowance_of_the_responsabile_tecnico(
    level: str, more: str, run: PayrollRun | None
) -> None:
    """100 euro for thirteen months, at level 1 alone."""
    plain, chief = (
        commercio_run(
            month=3 if run is None else 12,
            run=run,
            ccnl_id=_CCNL,
            level_code=level,
            category=_OPERAIO,
            roles=roles,
        ).period_gross
        for roles in (frozenset[str](), frozenset({"responsabile_tecnico"}))
    )

    assert chief - plain == Decimal(more)
