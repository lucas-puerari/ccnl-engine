"""Chimica affini PMI, art. 9 A (2009, p. 44): the ferie of a former operaio.

"L'anzianità di servizio afferente al periodo antecedente alla data di assegnazione
alla qualifica impiegatizia è considerata utile per il 50% della sua entità agli
effetti delle ferie, e per il 100% del trattamento di malattia ed infortunio e del
preavviso.  Agli effetti degli scatti di anzianità è considerata utile l'intera
anzianità di servizio prestata nella qualifica operaia."

An impiegato has 25 days of ferie from 11 years, 132 months (art. 21).  Of 180
months, 96 as an operaio count 48, with the 84 as an impiegato 132; 97 count 48.5,
so 131 whole ones, and the days are still 20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CODE = "leave_operaio_service_not_stated"


@pytest.mark.parametrize(
    ("category", "months", "as_operaio", "days", "noticed"),
    [
        (IMPIEGATO, 180, 0, 25, False),
        (IMPIEGATO, 180, 96, 25, False),
        (IMPIEGATO, 180, 97, 20, False),
        (IMPIEGATO, 180, None, 25, True),
        (IMPIEGATO, 131, None, 20, False),
        (IMPIEGATO, 263, None, 25, True),
        (IMPIEGATO, 264, None, 25, False),
        (OPERAIO, 180, 180, 23, False),
        (OPERAIO, 180, None, 23, False),
    ],
)
def test_half_the_service_as_an_operaio_counts_for_the_ferie(
    category: WorkerCategory,
    months: int,
    as_operaio: int | None,
    days: int,
    noticed: bool,
) -> None:
    """The days a year; a notice while the unstated service could lower them."""
    month = run(
        9,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        category=category,
        hired=date(2004, 1, 1),
        seniority=SeniorityFact(
            months,
            date(2026, 9, 1),
            SenioritySource.EMPLOYER_RECORDS,
            operaio_months=as_operaio,
        ),
    )
    ferie = month.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
    notices = [i for i in month.issues if i.code == _CODE]

    assert ferie.accrued_twelfths == Decimal(days)
    assert [n.blocks for n in notices] == [False] * noticed


def test_the_increments_count_the_whole_service() -> None:
    """The same pay with 97 months as an operaio and with none."""
    pays = {
        run(
            9,
            ccnl="chimica-affini-pmi-unionchimica",
            level="D",
            category=IMPIEGATO,
            hired=date(2004, 1, 1),
            seniority=SeniorityFact(
                180,
                date(2026, 9, 1),
                SenioritySource.EMPLOYER_RECORDS,
                operaio_months=earlier,
            ),
        ).period_gross
        for earlier in (0, 97)
    }

    assert len(pays) == 1
