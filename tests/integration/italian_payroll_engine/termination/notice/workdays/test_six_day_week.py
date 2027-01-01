"""Alimentari PMI art. 58: operai notice in days of a six-day week.

"6 giorni (40 ore) fino al 5° anno [...]; in caso di distribuzione
dell'orario di lavoro settimanale su 5 giorni, i giorni di preavviso sopra
indicati saranno riproporzionati in ragione del coefficiente 1,2 fermi
restando i valori orari": on five days 6 / 1.2 = 5 days of 8 hours, the
same 40 hours, so the same indemnity, 6/26 of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)


@pytest.mark.parametrize("week", [5, 6])
def test_the_operaio_indemnity_is_the_same_on_five_and_six_days(week: int) -> None:
    """No notice worked: the pay of 40 hours, 6/26 of the month, either week."""
    decisions, _ = _march(
        "alimentari-pmi-unionalimentari",
        "5",
        WorkerCategory.OPERAIO,
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
        full_time_week_days=week,
    )

    assert decisions[0] == ("notice_indemnity_due", Decimal("564.86"))
