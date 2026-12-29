"""Pubblici esercizi FIPE arts. 114 and 134, ferie and permits (2018 text).

Art. 134 c. 1: "Tutto il personale ha diritto ad un periodo di ferie nelle
misura di ventisei giorni", the week counted as six days.  Art. 114: the
annual reduction of 104 hours (balneari 108) holds the 32 hours of the ex
festività: 72 (76) hours of ROL and 32 of ex festività a year for a worker
hired before 2018 or past four years.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.types import LeaveBucket
from tests.mutation.italian_payroll_engine.leave.test_fipe_balneari_seasonal import (
    _year_balance,
)

_HIRED = date(2015, 1, 1)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_ferie_of_art_134() -> None:
    """Twenty-six days in a year of service."""
    balance = _year_balance(LeaveBucket.FERIE, hired_on=_HIRED)

    assert balance.accrued == Decimal(26)
    assert balance.exact


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("subsector", "rol"), [(None, Decimal(72)), ("stabilimenti_balneari", Decimal(76))]
)
def test_the_reduction_of_art_114(subsector: str | None, rol: Decimal) -> None:
    """104 (108) hours: the ROL and the 32 hours of ex festività."""
    ex = _year_balance(LeaveBucket.EX_FESTIVITA, hired_on=_HIRED, subsector=subsector)
    rest = _year_balance(LeaveBucket.ROL, hired_on=_HIRED, subsector=subsector)

    assert (rest.accrued, ex.accrued) == (rol, Decimal(32))
    assert rest.accrued + ex.accrued == rol + 32
