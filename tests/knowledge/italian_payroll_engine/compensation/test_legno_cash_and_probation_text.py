"""Legno arredamento: cash handling, and the end of a probation.

CCNL of 2010, regulation of the impiegati.  Art. 113 (PDF p. 137): "una
particolare indennità mensile pari al 6% del minimo contrattuale [...] e della
indennità di contingenza"; art. 54 (pp. 97-98) names it in the TFR base.

Art. 101 (p. 131): dismissed in probation past the first month, the second for
quadri and the former categories VII and VI, the impiegato is paid "fino alla
metà o alla fine del mese in corso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_HIRED, _LEFT = date(2026, 7, 20), date(2026, 9, 10)


@pytest.mark.parametrize(
    ("category", "amount"), [(_IMPIEGATO, ["139.38"]), (_OPERAIO, [])]
)
def test_cash_handling(category: WorkerCategory, amount: list[str]) -> None:
    """AS2: (1,804.61 + 518.45) x 6% = 139.38, for an impiegato alone."""
    result = month(
        "AS2",
        (2026, 9),
        category=category,
        employment={"roles": frozenset({"maneggio_denaro"})},
    )

    assert [i.amount for i in result.pay_items if "MANEGGIO_DENARO" in i.item_id] == [
        Decimal(i) for i in amount
    ]


@pytest.mark.parametrize(
    ("category", "level", "cause", "half"),
    [
        pytest.param(
            _IMPIEGATO, "AS2", TerminationCause.DISMISSAL, True, id="dismissed"
        ),
        pytest.param(
            _IMPIEGATO, "AS2", TerminationCause.RESIGNATION, False, id="resigned"
        ),
        pytest.param(
            _IMPIEGATO, "AC5", TerminationCause.DISMISSAL, False, id="second-month"
        ),
        pytest.param(_OPERAIO, "AS1", TerminationCause.DISMISSAL, False, id="operaio"),
    ],
)
def test_an_exit_in_probation(
    category: WorkerCategory, level: str, cause: TerminationCause, half: bool
) -> None:
    """Hired on 20 July 2026, out on 10 September, in the second month.

    To the middle of the month: half of the minimum, 1,804.61 / 2 = 902.31.
    Otherwise the nine weekdays from 1 to 10 September less the Sunday, 9/26.
    """
    spell = EmploymentPeriod(_HIRED, _LEFT, cause, probation_until=date(2026, 10, 19))
    result = month(
        level,
        (2026, 9),
        hired=_HIRED,
        category=category,
        employment={"employment_period": spell},
    )
    minimum = {"AS1": "598.48", "AS2": "624.67", "AC5": "820.76"}[level]
    (paid,) = [i.amount for i in result.pay_items if i.item_id.startswith("base_")]

    assert paid == Decimal("902.31" if half else minimum)
