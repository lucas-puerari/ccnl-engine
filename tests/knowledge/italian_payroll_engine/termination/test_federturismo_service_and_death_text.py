"""Industria turistica: the death of the worker and the conventional seniority.

CCNL of 14 November 2016 (PDF pages).

- Art. 150, p. 141: on a death "il trattamento di fine rapporto e l'indennità
  sostitutiva del preavviso saranno corrisposti agli aventi diritto".
- Art. 209, p. 179, of the travel firms: the war-disabled and the decorated have
  "agli effetti del preavviso, o della relativa indennità sostitutiva" a
  conventional seniority, "cumulabili fino al limite di trentasei mesi".

C2 in service from 1 January 2024, ended on 15 September 2026 after 32 months:
twenty days of notice (art. 138), 1,706.59 x 14 / 12 x 20 / 30 = 1,327.35.  In a
travel firm 1,686.59: 1,311.79; with 36 months more, 68, thirty days, 1,967.69,
and no more with 48.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.federturismo_cases import items, run
from tests.knowledge.italian_payroll_engine.termination.builders import decision

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_HIRED, _LAST = date(2024, 1, 1), date(2026, 9, 15)


def _indemnity(
    cause: TerminationCause, subsector: str | None, months: int | None = None
) -> Decimal | None:
    just_cause = False if cause is TerminationCause.DISMISSAL else None
    result = run(
        9,
        subsector,
        hired=_HIRED,
        period=EmploymentPeriod(_HIRED, _LAST, cause, just_cause=just_cause),
        events=(NoticeIndemnityEvent(_LAST, conventional_seniority_months=months),),
    )
    assert items(result, "tfr_")
    return decision(result, "notice_indemnity_due").amount


def test_the_heirs_have_the_notice_and_the_tfr() -> None:
    """The indemnity of a dismissal."""
    paid = _indemnity(TerminationCause.DEATH, "strutture_alberghiere")
    assert paid == Decimal("1327.35")


@pytest.mark.parametrize(
    ("months", "expected"), [(None, "1311.79"), (36, "1967.69"), (48, "1967.69")]
)
def test_the_conventional_seniority_of_a_travel_firm(
    months: int | None, expected: str
) -> None:
    """The months past the five years give the next notice."""
    paid = _indemnity(TerminationCause.DISMISSAL, "imprese_viaggi_turismo", months)
    assert paid == Decimal(expected)


@pytest.mark.parametrize("subsector", [None, "strutture_alberghiere"])
def test_no_other_firm_adds_it(subsector: str | None) -> None:
    """The months are refused, also when the firm does not say what it is."""
    with pytest.raises(InvalidInputError, match="no conventional seniority"):
        _indemnity(TerminationCause.DISMISSAL, subsector, 36)
