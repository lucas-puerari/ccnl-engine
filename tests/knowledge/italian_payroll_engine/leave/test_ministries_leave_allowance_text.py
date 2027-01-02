"""Shift allowances of the year before on the ferie of the ministries' staff.

CCNL 6 August 2026 art. 21(1-bis), PDF p. 29: "indennità di turno percepite nell'anno
solare diviso per 12 e diviso per 26 [...] corrisposta solo nel caso in cui il valore
calcolato [...] risulti almeno pari ad euro 5,00". From 1 January 2027 (c. 16, p. 31).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodFacts
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("funzioni-centrali-aran")


def _march(year: int, total: str | None, days: int = 5) -> tuple[Decimal, set[str]]:
    """Pay March with some days of ferie.

    Returns:
        The gross and the codes of the notices.
    """
    result = commercio_run(
        LeaveTakenEvent(date(year, 3, 1), LeaveBucket.FERIE, Decimal(days)),
        facts=PeriodFacts(
            prior_year_work_allowances=None if total is None else Decimal(total)
        ),
        run=PayrollRun.regular(year, 3),
        payment_date=date(year, 3, 27),
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
    )
    return gross_before_public_tfr(result), {n.code for n in result.notices}


@pytest.mark.parametrize(
    ("total", "days", "allowance"),
    [
        pytest.param("2400", 5, "38.46", id="five-days"),
        pytest.param("2400", 1, "7.69", id="one-day"),
        pytest.param("1560", 5, "25.00", id="exactly-five-euro"),
        pytest.param("1559.99", 5, "0.00", id="one-cent-less"),
    ],
)
def test_each_day_of_ferie_carries_a_share(
    total: str, days: int, allowance: str
) -> None:
    """2,400 / 312 = 7.6923 a day: 7.69, or 38.46 for five. 1,560 / 312 = 5.00."""
    plain, _ = _march(2027, "0", days)
    paid, notices = _march(2027, total, days)
    assert paid - plain == Decimal(allowance)
    assert "prior_year_work_allowances_unknown" not in notices


def test_the_clause_starts_in_2027_and_asks_for_the_total() -> None:
    """In 2026 the month stays 1,834.56; in 2027 an unstated total is asked for."""
    assert _march(2026, "2400")[0] == Decimal("1834.56")
    plain, _ = _march(2027, "0")
    unstated, notices = _march(2027, None)
    assert unstated == plain
    assert "prior_year_work_allowances_unknown" in notices
