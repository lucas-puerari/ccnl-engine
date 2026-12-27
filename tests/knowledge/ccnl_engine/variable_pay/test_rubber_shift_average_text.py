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

from ccnl_engine.events import SicknessEpisode
from ccnl_engine.run.models import PayrollRun
from tests.knowledge.ccnl_engine.federmeccanica_cases import OPERAIO
from tests.knowledge.ccnl_engine.variable_pay.test_unimatica_shift_premiums_text import (
    _run as _shift_run,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

run = partial(
    _shift_run,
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


def test_the_average_in_a_month_of_sickness() -> None:
    """Art. 14 includes the premium in the sickness pay of the whole month."""
    sick = SicknessEpisode("s", date(2026, 3, 1), date(2026, 3, 31))
    month = PayrollRun.regular(2026, 3)
    found, plain = run(month, _AVERAGE, sick), run(month, Decimal(0), sick)

    assert found.period_gross - plain.period_gross == Decimal(100)
