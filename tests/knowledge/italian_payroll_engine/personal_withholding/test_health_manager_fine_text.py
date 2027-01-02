"""The disciplinary fine of the health managers is an amount in euro.

CCNL Area Sanità 2019-2021 of 23 January 2024, art. 49 c. 4 (PDF p. 81): "La
sanzione disciplinare dal minimo della censura scritta fino alla multa da € 200
a € 500 si applica, graduando l'entità della stessa".  The employer states the
fine; the run takes it off the net pay, never more than 500.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_AGREEMENTS = [
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
]
pytestmark = pytest.mark.census(
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
)


def _march(agreement: str, *fines: DisciplinaryFineEvent) -> PeriodResult:
    return commercio_run(*fines, ccnl_id=agreement, level_code="DIRIGENTE")


def _fine(amount: str) -> DisciplinaryFineEvent:
    return DisciplinaryFineEvent(date(2026, 3, 10), Decimal(amount))


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues if i.code.startswith("disciplinary_fine")}


@pytest.mark.parametrize(
    ("stated", "withheld", "codes"),
    [
        pytest.param("200", "200", set(), id="minimum"),
        pytest.param("350", "350", set(), id="middle"),
        pytest.param("500", "500", set(), id="maximum"),
        pytest.param("600", "500", {"disciplinary_fine_above_cap"}, id="over"),
    ],
)
@pytest.mark.parametrize("agreement", _AGREEMENTS)
def test_fine_is_withheld_within_the_range(
    agreement: str, stated: str, withheld: str, codes: set[str]
) -> None:
    """Art. 49 c. 4: the net pay falls by the fine, by 500 for one of 600."""
    fined = _march(agreement, _fine(stated))
    assert _march(agreement).period_net - fined.period_net == Decimal(withheld)
    assert _codes(fined) == codes


@pytest.mark.parametrize("agreement", _AGREEMENTS)
def test_fine_under_the_range_has_a_notice(agreement: str) -> None:
    """Art. 49 c. 4: a fine of 199.99 is under the 200 of the clause."""
    fined = _march(agreement, _fine("199.99"))
    assert _march(agreement).period_net - fined.period_net == Decimal("199.99")
    assert _codes(fined) == {"disciplinary_fine_below_minimum"}
