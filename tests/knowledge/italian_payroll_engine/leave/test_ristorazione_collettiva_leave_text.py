"""Ristorazione collettiva arts. 114 and 134: the ferie and the permits.

CCNL of 8 February 2018 (PDF pp. 94 and 104): "ventisei giorni" of ferie;
104 hours a year, the 32 of the ex festività included.  Hired after 1 January
2018: the 32 hours for two years, 36 more past two and the whole, 72, past four
(c. 4).  C. 6: "per i lavoratori coinvolti nei cambi di gestione verrà
considerata l'anzianità di servizio acquisita nei settori del presente
Contratto", so the service with the outgoing contractor counts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING
from tests.mutation.italian_payroll_engine.leave.test_fipe_balneari_seasonal import (
    _year_balance,
)

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


def test_the_ferie_are_twenty_six_days() -> None:
    """Art. 134 c. 1, on the week of six days."""
    balance = _year_balance(
        LeaveBucket.FERIE, hired_on=date(2025, 1, 1), ccnl_id=CATERING
    )

    assert balance.accrued == Decimal(26)


@pytest.mark.parametrize(
    ("hired_on", "sector_months", "rol"),
    [
        (date(2025, 12, 1), 1, 0),
        (date(2023, 12, 1), 25, 36),
        (date(2021, 12, 1), 49, 72),
        (date(2025, 12, 1), 30, 36),
        (date(2025, 12, 1), 60, 72),
    ],
    ids=[
        "new",
        "past-two",
        "past-four",
        "taken-over-30-months",
        "taken-over-60-months",
    ],
)
def test_the_permits_follow_the_service_in_the_sector(
    hired_on: date, sector_months: int, rol: int
) -> None:
    """Art. 114 cc. 1-6: 32 hours always, the ROL by the service."""
    rest = _year_balance(
        LeaveBucket.ROL,
        hired_on=hired_on,
        seniority_months=sector_months,
        ccnl_id=CATERING,
    )
    ex = _year_balance(LeaveBucket.EX_FESTIVITA, hired_on=hired_on, ccnl_id=CATERING)

    assert (rest.accrued, ex.accrued) == (Decimal(rol), Decimal(32))
