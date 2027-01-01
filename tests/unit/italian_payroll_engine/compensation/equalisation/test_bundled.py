"""The elemento perequativo of the metalworking CCNLs, end to end.

Federmeccanica, CCNL 5 February 2021, Sez. Quarta Tit. IV Art. 13, printed
pp. 177-178 (sha256
ff182dd8aeb42b15b236c48775030a12720b9affabba460d38e426ec7be5c151);
Unionmeccanica-Confapi, CCNL 3 July 2017, Art. 48, p. 122 (sha256
c3e694dc561879c0b5ef510d0e931a16e3562f073a88e8a06a210fbf00451fad): 485 euro
a year with the June pay to the worker in service on 1 January of a firm
without second-level bargaining, by the months of the year before,
"onnicomprensiva e non incidente sul Tfr".
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNLS = [("metalmeccanico-federmeccanica", "C3"), ("metalmeccanico-confapi", "5")]


@pytest.mark.parametrize(("ccnl_id", "level"), _CCNLS)
def test_the_data_pays_485_a_year_in_june(ccnl_id: str, level: str) -> None:
    """The element of the CCNL data: 485 a year, June, a month past 15 days."""
    element = load_ccnl(ccnl_id).parameters.equalisation_element
    assert element is not None
    assert (element.yearly, element.paid_in_month, element.month_min_days) == (
        Decimal(485),
        6,
        16,
    )
