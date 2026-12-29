"""Logistica craft section art. 5, the hires over 29 (testo unico, p. 108).

Read on the page image: "Nei primi 5 anni di rapporto la retribuzione sarà
calcolata applicando le seguenti percentuali riferite al livello di
inquadramento", 85%, 90%, 90%, 95% and 95%; suspended "per i contratti
stipulati a far data dal 1° agosto 2023" and until 31 March 2024.

At level 3 in June 2026 the minimo is 1,916.84, the EPA 30.00 and the EDR 9.70:
1,956.54 in all, 39.70 of it whole.  A scatto is 24.27 every two years.

- first year, 1,916.84 x 0.85 = 1,629.31, the month 1,669.01;
- second year, x 0.90 = 1,725.16, the month 1,764.86;
- third year, the same with one scatto, 1,789.13;
- fourth year, x 0.95 = 1,821.00, with one scatto 1,884.97;
- fifth year, with two scatti, 1,909.24;
- sixth year, the whole minimo and two scatti, 2,005.08.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _gross(
    hired: date, *, reduced: bool = True, subsector: str | None = "artigianato"
) -> Decimal:
    """Return the gross of June 2026 of a worker of level 3.

    Returns:
        The gross of the month.
    """
    return commercio_run(
        month=6,
        ccnl_id="logistica-trasporto-confetra",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=reduced),
        employment_period=EmploymentPeriod(hired, None),
        employer=EmployerProfile(headcount=Headcount(12), subsector=subsector),
    ).period_gross


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_craft_hire_over_29_is_paid_a_share_of_the_minimo() -> None:
    """85, 90, 90, 95 and 95% by year; the EPA, the EDR and the scatti whole."""
    assert _gross(date(2026, 1, 1)) == Decimal("1669.01")
    assert _gross(date(2025, 6, 1)) == Decimal("1764.86")
    assert _gross(date(2024, 6, 1)) == Decimal("1789.13")
    assert _gross(date(2023, 6, 1)) == Decimal("1884.97")
    assert _gross(date(2022, 6, 1)) == Decimal("1909.24")
    assert _gross(date(2021, 6, 1)) == Decimal("2005.08")
    assert _gross(date(2026, 1, 1), reduced=False) == Decimal("1956.54")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_suspended_months_take_no_reduced_pay() -> None:
    """A hire of 1 August 2023 to 31 March 2024 is refused, one of April is not."""
    for hired in (date(2023, 8, 1), date(2024, 3, 31)):
        with pytest.raises(InvalidInputError, match="was suspended on"):
            _gross(hired)
    assert _gross(date(2024, 4, 1)) == Decimal("1789.13")


def test_the_other_firms_have_no_reduced_pay() -> None:
    """The clause is of the craft section: the main section refuses it."""
    with pytest.raises(InvalidInputError, match="has no entry pay"):
        _gross(date(2026, 1, 1), subsector=None)
