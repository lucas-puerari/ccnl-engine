"""Construction: the operaio dismissed in a month without hours (art. 19 c. 2 TUIR).

The notice indemnity is all the pay of the month.  The INPS is one amount, on
the base rounded to the euro (CNA level 3: 751.88, 9.44% of 752 = 70.99), and
the indemnity is taxed net of the whole of it: 680.89.  No cent is left on the
ordinary taxable, which was -0.05, -0.01, -0.01 and -0.04 at levels 2, 3, 4
and 6 of CNA: the run stopped on a negative year-to-date taxable.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import dismissed, notice_paid

_CNA, _ANCE = "edilizia-artigianato-cna", "edilizia-ance"
_CONFAPI, _ANCPL = "edilizia-pmi-confapi-aniem", "edilizia-cooperative-ancpl"


@pytest.mark.parametrize(
    ("ccnl", "level", "indemnity", "inps", "net"),
    [
        pytest.param(_CNA, "1", "623.16", "58.81", "564.35", id="cna-1"),
        pytest.param(_CNA, "2", "694.52", "65.61", "628.91", id="cna-2"),
        pytest.param(_CNA, "3", "751.88", "70.99", "680.89", id="cna-3"),
        pytest.param(_CNA, "4", "793.97", "74.96", "719.01", id="cna-4"),
        pytest.param(_CNA, "5", "838.19", "79.11", "759.08", id="cna-5"),
        pytest.param(_ANCE, "3", "762.33", "72.31", "690.02", id="ance-3"),
        pytest.param(_CONFAPI, "1", "537.26", "50.96", "486.30", id="confapi-1"),
        pytest.param(_ANCPL, "3", "658.39", "62.44", "595.95", id="ancpl-3"),
    ],
)
def test_the_notice_alone_leaves_no_ordinary_taxable(
    ccnl: str, level: str, indemnity: str, inps: str, net: str
) -> None:
    """Its INPS is the INPS of the run, and the ordinary taxable is zero."""
    result = dismissed(ccnl, level, WorkerCategory.OPERAIO)

    assert notice_paid(result) == [Decimal(indemnity)]
    (tax,) = (d.inputs for d in result.decisions if "indemnity" in d.inputs)
    assert (tax["employee_inps"], tax["taxable"]) == (Decimal(inps), Decimal(net))
    assert result.contribution_breakdown is not None
    assert result.contribution_breakdown.employee == Decimal(inps)
    assert result.closing_state.cash.earnings.taxable == 0
