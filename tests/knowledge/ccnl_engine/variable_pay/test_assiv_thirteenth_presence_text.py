"""2013 art. 108, PDF p. 75: GPG daily allowances enter only the thirteenth.

Ten nights of road-zone service at EUR 5.61 and ten risk days at EUR 3.12
per month for twelve months give (10 * 5.61 + 10 * 3.12) = EUR 87.30.
The employer supplies the monthly average earned in the thirteenth year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import PeriodFacts
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.run.models import PayrollRun
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(ccnl: str, month: int, kind: str, average: Decimal | None) -> PeriodResult:
    """Return a year-long worker's requested monthly or extra-month run.

    Returns:
        The payroll result for the specified run.
    """
    run = (
        PayrollRun.thirteenth(2026, month)
        if kind == "thirteenth"
        else PayrollRun.fourteenth(2026, month)
        if kind == "fourteenth"
        else PayrollRun.regular(2026, month)
    )
    return commercio_run(
        month=month,
        run=run,
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road", "gpg_risk_road"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(thirteenth_presence_average=average),
    )


def test_only_the_thirteenth_holds_the_gpg_average() -> None:
    """Twelve months of EUR 87.30 daily allowances pay EUR 87.30 once."""
    thirteenth = _run("vigilanza-privata-assiv", 12, "thirteenth", Decimal("87.30"))
    fourteenth = _run("vigilanza-privata-assiv", 6, "fourteenth", Decimal("87.30"))
    regular = _run("vigilanza-privata-assiv", 4, "regular", Decimal("87.30"))
    assert amounts(thirteenth, "allowance_thirteenth_presence_average") == [
        Decimal("87.30")
    ]
    assert amounts(fourteenth, "allowance_thirteenth_presence_average") == []
    assert amounts(regular, "allowance_thirteenth_presence_average") == []


def test_other_agreements_cannot_accept_this_average() -> None:
    """A daily GPG-only thirteenth input cannot alter another agreement."""
    with pytest.raises(InvalidInputError, match="no clause puts daily presence"):
        _run("uneba-uneba", 12, "thirteenth", Decimal("87.30"))
