"""Federmeccanica 22 November 2025, the scatti after an apprenticeship.

Annex on the professional apprenticeship, art. 13 (PDF p. 227): for the worker
kept in service "ai fini della maturazione degli aumenti periodici di
anzianità, a decorrere dal 1° ottobre 2017, il periodo di apprendistato sarà
computato nella misura del 65%".

C3 kept on 1 January 2026 after 36 months: 36 x 65% = 23.4 months.  January
has 23.4 and no scatto; February 24.4 and the first one, 29.64.  Without an
apprenticeship the first one comes on 1 January 2028, 23 months later.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_KEPT = date(2026, 1, 1)
_SCATTI = "seniority_2026-0{month}-regular"
_NOTICE = "apprenticeship_duration_unknown"


def _fact(months: int | None) -> SeniorityFact:
    return SeniorityFact(
        0, _KEPT, SenioritySource.EMPLOYER_RECORDS, apprenticeship_months=months
    )


@pytest.mark.parametrize(
    ("month", "apprenticeship", "scatti"),
    [(1, 36, "0"), (2, 36, "29.64"), (2, 0, "0")],
    ids=["month-kept", "one-month", "none"],
)
def test_the_first_scatto_after_an_apprenticeship(
    month: int, apprenticeship: int, scatti: str
) -> None:
    """65% of the apprenticeship stands in the months of the first scatto."""
    result = run(month, hired=date(2023, 1, 1), seniority=_fact(apprenticeship))

    assert paid(result, _SCATTI.format(month=month)) == Decimal(scatti)
    assert _NOTICE not in {i.code for i in result.issues}


def test_an_unstated_apprenticeship_is_noticed() -> None:
    """The run counts the service alone, says so and does not stop."""
    result = run(2, hired=date(2023, 1, 1), seniority=_fact(None))

    assert paid(result, _SCATTI.format(month=2)) == Decimal(0)
    (notice,) = (i for i in result.issues if i.code == _NOTICE)
    assert notice.fact == "apprenticeship_months"
    assert not notice.blocks
