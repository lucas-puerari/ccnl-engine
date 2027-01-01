"""INPS pays no sickness indemnity to the impiegati of the artigianato.

The INPS table ARTIGIANATO of circ. 136/2007 charges the 2.22% malattia on
the operai alone: the employer pays the whole sick pay of an impiegato.
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from tests.knowledge.italian_payroll_engine.compensation.hourly.test_absence_accrual import (  # noqa: E501
    _CNA,
)


def test_the_artigianato_covers_the_operai_alone() -> None:
    """Operai covered, impiegati and quadri not."""
    rates = load_sick_pay_rates()
    sector = str(load_ccnl(_CNA).meta.tax_sector)

    assert rates.covers(sector, "operaio", "permanent") is True
    assert rates.covers(sector, "impiegato", "permanent") is False
    assert rates.covers(sector, "quadro", "permanent") is False
