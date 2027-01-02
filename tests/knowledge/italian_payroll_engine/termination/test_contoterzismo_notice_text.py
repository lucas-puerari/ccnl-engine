"""Contoterzismo art. 38 (CCNL 2024-2027, signed scan, PDF p. 37).

Permanent staff: "operai: 2 mesi in caso di licenziamento ed 1 mese in caso
di dimissioni"; impiegati, "fino a 5 anni / oltre 5 fino a 10 / oltre i 10",
1, 2, 3 months for levels 5 and 4 and 2, 3, 4 for levels 3, 2 and 1.

The indemnity of level 4 (1,793.53 x 14 / 12 = 2,092.45 a month), act of 2
March 2026 ending that day: 2 months to 1 May, 60 of 61 days unworked,
2,092.45 x 2 x 60 / 61 = 4,116.30; 1 month to 1 April, x 30 / 31 = 2,024.95.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_ID = "contoterzismo-caiagromec"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_ACT = date(2026, 3, 2)


def _months(level: str, category: WorkerCategory, hired: date, cause: object) -> object:
    result = terminate(Leaver(_ID, level, hired, category), _ACT, cause)  # type: ignore[arg-type]
    reason = "notice_indemnity_due" if cause is _D else "notice_withheld_from_worker"
    return decision(result, reason).inputs["indemnity_months"]


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize("level", ["6", "5", "4", "3", "2"])
def test_the_months_of_an_operaio(level: str) -> None:
    """Two months on dismissal, one on resignation."""
    hired = date(2023, 1, 1)

    assert _months(level, _OP, hired, _D) == Decimal(2)
    assert _months(level, _OP, hired, _R) == Decimal(1)


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("levels", "months"),
    [(("5", "4"), (1, 2, 3)), (("3", "2", "1"), (2, 3, 4))],
    ids=["5-and-4", "3-to-1"],
)
def test_the_months_of_an_impiegato_by_service(
    levels: tuple[str, ...], months: tuple[int, int, int]
) -> None:
    """The same months for either party, up to 5, up to 10 and over 10 years."""
    for level in levels:
        for hired, expected in zip(
            (date(2023, 1, 1), date(2018, 1, 1), date(2014, 1, 1)), months, strict=True
        ):
            assert _months(level, _IM, hired, _D) == Decimal(expected)
            assert _months(level, _IM, hired, _R) == Decimal(expected)


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("category", "amount"),
    [(_OP, "4116.30"), (_IM, "2024.95")],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity_of_level_4(category: WorkerCategory, amount: str) -> None:
    """The pay of the days of notice not worked."""
    result = terminate(Leaver(_ID, "4", date(2025, 1, 1), category), _ACT)

    assert decision(result, "notice_indemnity_due").amount == Decimal(amount)
