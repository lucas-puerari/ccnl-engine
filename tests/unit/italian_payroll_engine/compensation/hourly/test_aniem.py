"""Edilizia PMI Confapi Aniem: the operai paid by the hour with the Edilcassa.

Level 3 operaio hired in 2020: minimo 1,414.38, ex contingenza 520.00, EDR
10.33.  Art. 11: the hourly quota is 1/173 of the monthly elements; Art. 5
the 4.95% riposi annui in cash, Art. 18 the 18.5% accrued with the
Edilcassa, 14.20% of it withheld (Allegato E), both on the minimo and the
contingenza; Art. 26 the sick pay of the operai by hourly coefficients.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    WorkerCategory,
)

pytestmark = pytest.mark.legal_scenario

_ANIEM = "edilizia-pmi-confapi-aniem"


def test_the_operai_take_twelve_monthly_payments_and_the_comporto() -> None:
    """The gratifica is accrued with the Edilcassa; 270 or 365 days of job."""
    ccnl = load_ccnl(_ANIEM)
    months = ccnl.parameters.additional_months_by_category[WorkerCategory.OPERAIO]
    rules = ccnl.work_rules
    assert rules is not None
    operai = rules.sickness_rules_by_category[WorkerCategory.OPERAIO]

    assert months.value_at(date(2026, 1, 1)) == 12
    assert [
        (b.seniority_months_from, b.comporto_days) for b in operai.comporto_bands
    ] == [
        (0, 270),
        (42, 365),
    ]
