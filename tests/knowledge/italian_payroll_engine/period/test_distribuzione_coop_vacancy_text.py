"""Distribuzione cooperativa: the indennità di vacanza contrattuale of 2027.

Renewal of 29 March 2024 (CNEL 183889) art. 9 A c. 5, p. 3: "In assenza di
accordo, dopo un periodo di 6 mesi dalla data di scadenza del CCNL [...] sarà
corrisposto ai lavoratori dipendenti un elemento provvisorio della retribuzione".
The CCNL expires on 31 March 2027, so the runs from 1 October 2027 say that the
element may be due.
"""

from __future__ import annotations

import pytest

from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import run


@pytest.mark.census("distribuzione-cooperativa-ancc")
@pytest.mark.parametrize(("month", "marked"), [(9, False), (10, True)])
def test_the_vacancy_allowance_is_marked_from_october_2027(
    month: int, *, marked: bool
) -> None:
    """Six months after the expiry, not before."""
    result = run(month, year=2027)

    assert ("vacancy_allowance_2027" in repr(result)) is marked
