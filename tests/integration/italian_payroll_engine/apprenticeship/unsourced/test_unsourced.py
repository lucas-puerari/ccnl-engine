"""Assofarm: apprenticeship destinations admitted but not priced.

Art. 7 c. 4 (PDF p. 10) admits the apprenticeship towards the "Primo
livello farmacista collaboratore, Secondo, Terzo e Quarto livello"; Annex F
(p. 46) prints the entry, intermediate and exit levels only for the Primo
and the Quarto.  An apprentice to the Secondo or Terzo livello is refused,
at month 11 and at month 12 alike, because the schedule is not sourced, and
the refusal names the data to acquire; the Primo and the Quarto are paid; a
level the article does not admit stays out of the tracks.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, NoPensionFund
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_CCNL = "farmacie-municipalizzate-assofarm"


def _january(level: str, months: int) -> None:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        contract_type=Apprentice(months),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        seniority=new_hire(2025),
        pension_fund=NoPensionFund(),
        roles=frozenset(),
    )
    regular_period(ccnl_id=_CCNL, level_code=level, month=1, employment=employment)


@pytest.mark.parametrize("months", [11, 12])
@pytest.mark.parametrize("level", ["2", "3"])
def test_an_admitted_level_without_schedule_names_the_missing_data(
    level: str, months: int
) -> None:
    """Refused as not sourced, not as outside the contract."""
    with pytest.raises(OutOfScopeError) as refusal:
        _january(level, months)

    assert refusal.value.reason == "schedule_not_sourced"
    assert "Art. 7 c. 4" in str(refusal.value)
    assert "Annex F" in str(refusal.value)


@pytest.mark.parametrize("level", ["1", "4"])
def test_a_priced_level_is_paid(level: str) -> None:
    """The Primo and the Quarto livello keep their tracks."""
    _january(level, 11)


def test_a_level_outside_the_article_has_no_track() -> None:
    """The Quinto livello is not a destination of art. 7 c. 4."""
    with pytest.raises(OutOfScopeError) as refusal:
        _january("5", 11)

    assert refusal.value.reason == "no_track"
