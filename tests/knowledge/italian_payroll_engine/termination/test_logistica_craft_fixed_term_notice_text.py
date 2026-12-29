"""Logistica craft section art. 6 F, the resignation of a fixed term (p. 110).

Read on the page image: the worker who leaves without just cause "dovrà
rispettare un preavviso di 20 giorni di calendario, 6 giorni per il personale
operaio non viaggiante, in assenza dei quali il datore di lavoro può
trattenere il corrispondente importo della retribuzione".

The act is of 10 March 2026 and the notice runs from the 11th, on the monthly
pay and the ratei of the 13th and the 14th, a day the thirtieth of a month:

- level 3 operaio, 1,946.84 x 14 / 12 = 2,271.31 a month, x 6 / 30 = 454.26;
- level 3 impiegato, x 20 / 30 = 1,514.21;
- the same operaio with a term of the 13th, three days, 227.13;
- a C3 driver, 2,021.61 x 14 / 12 = 2,358.55 a month, x 20 / 30 = 1,572.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import FixedTerm, TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_WITHHELD = "notice_withheld_from_worker"


def _owed(
    category: WorkerCategory,
    ccnl_id: str,
    level: str,
    term: date = date(2026, 12, 31),
) -> Decimal | None:
    """Return what a craft fixed-term worker who left on 10 March owes.

    Returns:
        The amount of the decision.
    """
    worker = Leaver(
        ccnl_id,
        level,
        date(2025, 9, 1),
        category,
        FixedTerm(renewals=0, term_ends_on=term),
        subsector="artigianato",
    )
    result = terminate(worker, date(2026, 3, 10), TerminationCause.RESIGNATION)
    return decision(result, _WITHHELD).amount


@pytest.mark.census("logistica-trasporto-confetra")
def test_an_operaio_owes_six_days() -> None:
    """Six calendar days from the day after the act."""
    owed = _owed(WorkerCategory.OPERAIO, "logistica-trasporto-confetra", "3")
    assert owed == Decimal("454.26")


@pytest.mark.census("logistica-trasporto-confetra")
def test_an_impiegato_owes_twenty_days() -> None:
    """Twenty calendar days, not from the 1st or the 16th as art. 36."""
    owed = _owed(WorkerCategory.IMPIEGATO, "logistica-trasporto-confetra", "3")
    assert owed == Decimal("1514.21")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_notice_ends_with_the_term() -> None:
    """A term of 13 March leaves three days of notice."""
    owed = _owed(
        WorkerCategory.OPERAIO, "logistica-trasporto-confetra", "3", date(2026, 3, 13)
    )
    assert owed == Decimal("227.13")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_driver_owes_twenty_days() -> None:
    """The six days are of the operai who do not travel."""
    owed = _owed(
        WorkerCategory.OPERAIO, "logistica-trasporto-confetra-viaggiante", "C3"
    )
    assert owed == Decimal("1572.36")
