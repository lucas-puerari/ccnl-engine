"""Ortofrutticoli seasonal staff, CCNL 2024-2027 art. 72 (p. 81).

The 'personale assunto con contratto a tempo determinato stagionale' is paid
the paga conglobata of the hours worked (monthly over 173) and 'una
indennità pari al 34,45% [...] con esclusione di tutte le ore di lavoro
straordinario'; TFR 'nella misura del 7,40% da computarsi su tutte le
somme'. Level 5, January 2026, 1,653.71 a month, 120 hours: 1,653.71 / 173 x
120 = 1,147.08, indemnity 1,147.08 x 0.3445 = 395.17; TFR 7.40% of 1,542.25
= 114.13 less the 0.50% contribution of L. 297/1982 art. 3 (7.71) = 106.42.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.fixed_term.rules import (
    overtime_hours,
    with_fixed_term_pay,
)
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    FixedTerm,
    WorkerCategory,
)

_CCNL_ID = "ortofrutticoli-agrumari"
_SEASONAL = FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL)


def test_the_indemnity_leaves_out_the_overtime() -> None:
    """'con esclusione di tutte le ore di lavoro straordinario'."""
    ccnl = with_fixed_term_pay(load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, _SEASONAL)
    events = (OvertimeEvent(date(2026, 1, 15), Decimal(10)),)
    assert overtime_hours(ccnl, events) == 0


@pytest.mark.census("ortofrutticoli-agrumari")
def test_the_seasonal_worker_takes_no_sunday_holiday_quota() -> None:
    """Art. 55: the holidays of the seasonal staff are in the art. 72 percentage."""
    seasonal = with_fixed_term_pay(
        load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, _SEASONAL
    )
    assert seasonal.work_rules is not None
    assert seasonal.work_rules.sunday_holidays is None
    ordinary = with_fixed_term_pay(
        load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, FixedTerm()
    )
    assert ordinary.work_rules is not None
    assert ordinary.work_rules.sunday_holidays is not None
