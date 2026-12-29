"""Gomma plastica, signed base Art. 14 (PDF p. 40), shift averages.

The caller states EUR 100 monthly as the average of the last twelve months
of regular shift premiums. EUR 100 enters the whole 13th and a whole month
of sickness, as it does the ferie and additional rest named by Art. 14.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import OPERAIO
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_unimatica_shift_premiums_text as text,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

run = partial(
    text._run,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    level="I",
    category=OPERAIO,
)
_AVERAGE = Decimal(100)


def test_the_yearly_average_in_the_thirteenth() -> None:
    """The average EUR 100 adds to all twelve twelfths of the 13th."""
    month = PayrollRun.thirteenth(2026, 12)
    found, plain = run(month, _AVERAGE), run(month, Decimal(0))

    assert found.period_gross - plain.period_gross == Decimal(100)


def test_five_days_of_ferie_hold_the_shift_average() -> None:
    """Art. 14: five days of EUR 100 / 21.625 = EUR 23.12."""
    ferie = LeaveTakenEvent(date(2026, 6, 15), LeaveBucket.FERIE, Decimal(5))
    month = PayrollRun.regular(2026, 6)
    found, plain = run(month, _AVERAGE, ferie), run(month, Decimal(0), ferie)

    difference = (found.period_gross - plain.period_gross).quantize(Decimal("0.01"))
    assert difference == Decimal("23.12")


def test_a_month_without_ferie_gets_no_leave_average() -> None:
    """An average stated without leave is not a second monthly salary."""
    month = PayrollRun.regular(2026, 6)
    found, plain = run(month, _AVERAGE), run(month, Decimal(0))

    assert found.period_gross - plain.period_gross == Decimal(0)


def test_the_average_in_a_month_of_sickness() -> None:
    """Art. 14 includes the premium in the sickness pay of the whole month."""
    sick = SicknessEpisode("s", date(2026, 3, 1), date(2026, 3, 31))
    month = PayrollRun.regular(2026, 3)
    found, plain = run(month, _AVERAGE, sick), run(month, Decimal(0), sick)

    assert found.period_gross - plain.period_gross == Decimal(100)
