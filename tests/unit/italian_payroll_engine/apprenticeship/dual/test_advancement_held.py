"""Accordo interconfederale artigianato 1 febbraio 2018, point 9 (EBNA p. 95).

A first-level apprentice who missed the school objectives "riceverà anche per
il successivo anno di apprendistato la percentuale retributiva percepita
durante l'anno precedente": month 18 is paid at the first year's 45%, the
pay of month 6, instead of the second year's 55%.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.dual.rules import dual_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.errors import InvalidInputError

_HOURS = DualHours(Decimal(0), Decimal(0), Decimal(160))
LEVEL = "4"


def _chain(
    ccnl_id: str,
    level: str,
    track: str,
    month: int,
    *,
    held: bool,
    school_year: int | None = None,
) -> MonthlyPayChain:
    ccnl = load_ccnl(ccnl_id)
    apprentice = Apprentice(
        month,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        track=track,
        hours=_HOURS,
        school_year=school_year,
        advancement_held=held,
    )
    return dual_chain(
        ccnl,
        ccnl.level_by_code(level),
        apprentice,
        0,
        frozenset(),
        date(2026, 6, 1),
        worker_category=None,
        seniority_months=None,
    )


def _metal(month: int, *, held: bool, school_year: int | None = None) -> Decimal:
    chain = _chain(
        "metalmeccanico-artigianato",
        LEVEL,
        "primo_livello",
        month,
        held=held,
        school_year=school_year,
    )
    return chain.base


@pytest.mark.parametrize("school_year", [None, 2])
def test_a_held_year_pays_the_rate_of_the_year_before(school_year: int | None) -> None:
    """Month 18 held is paid as month 6, below the second year's rate."""
    held = _metal(18, held=True, school_year=school_year)
    assert held == _metal(6, held=False)
    assert held < _metal(18, held=False)


def test_the_year_after_the_held_one_advances_again() -> None:
    """Without the fact, month 30 takes the third year's rate."""
    assert _metal(30, held=False) > _metal(18, held=False)


@pytest.mark.parametrize(("month", "school_year"), [(6, None), (18, 1)])
def test_the_first_year_has_no_previous_rate(
    month: int, school_year: int | None
) -> None:
    """A held advancement in the first year is an input error."""
    with pytest.raises(InvalidInputError) as error:
        _metal(month, held=True, school_year=school_year)
    assert error.value.field == "Apprentice.advancement_held"


def test_a_track_without_the_rule_rejects_the_fact() -> None:
    """Edilizia ANCE sets no rule for school objectives not met."""
    with pytest.raises(InvalidInputError, match="no rule for school objectives"):
        _chain("edilizia-ance", "1", "qualifica_altri", 18, held=True)


def test_the_fact_must_be_a_bool() -> None:
    """A non-boolean value is rejected at construction."""
    with pytest.raises(InvalidInputError):
        Apprentice(18, advancement_held="yes")  # type: ignore[arg-type]
