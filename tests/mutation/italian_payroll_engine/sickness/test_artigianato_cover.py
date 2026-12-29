"""INPS pays no sickness indemnity to the impiegati of the artigianato.

The INPS table ARTIGIANATO of circ. 136/2007 charges the 2.22% malattia on
the operai alone: the employer pays the whole sick pay of an impiegato.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from tests.mutation.italian_payroll_engine.compensation.hourly.test_absence_accrual import (  # noqa: E501
    _CNA,
    _march,
    _sickness,
)


def test_the_artigianato_covers_the_operai_alone() -> None:
    """Operai covered, impiegati and quadri not."""
    rates = load_sick_pay_rates()
    sector = str(load_ccnl(_CNA).meta.tax_sector)

    assert rates.covers(sector, "operaio", "permanent") is True
    assert rates.covers(sector, "impiegato", "permanent") is False
    assert rates.covers(sector, "quadro", "permanent") is False


def test_a_cna_impiegato_is_paid_by_the_employer_alone() -> None:
    """12 days of a level 7: the deduction paid back by the employer."""
    result = _march(
        _CNA, _sickness(12), category=WorkerCategory.IMPIEGATO, hours=None, level="7"
    )
    items = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}

    assert "sickness_inps_cover_unknown" not in {i.code for i in result.issues}
    assert "inps" not in items
    assert items["intg"] + items["crnz"] == items["abs"] == Decimal("1301.17")
