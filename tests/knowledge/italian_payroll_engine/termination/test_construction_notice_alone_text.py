"""Construction: the operaio dismissed in a month without hours (art. 19 c. 2 TUIR).

The notice indemnity is all the pay of the month.  The INPS is one amount, on
the base rounded to the euro (CNA level 3: 751.88, 9.49% of 752 = 71.36, 0.30% of
it for the CIGS of a building firm of 20 employees), and
the indemnity is taxed net of the whole of it: 680.52.  No cent is left on the
ordinary taxable, which was -0.05, -0.01, -0.01 and -0.04 at levels 2, 3, 4
and 6 of CNA: the run stopped on a negative year-to-date taxable.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    dismissed,
    notice_paid,
)

_CNA, _ANCE = "edilizia-artigianato-cna", "edilizia-ance"
_CONFAPI, _ANCPL = "edilizia-pmi-confapi-aniem", "edilizia-cooperative-ancpl"


@pytest.mark.parametrize(
    ("ccnl", "level", "indemnity", "inps", "net"),
    [
        pytest.param(_CNA, "1", "623.16", "59.12", "564.04", id="cna-1"),
        pytest.param(_CNA, "2", "694.52", "65.96", "628.56", id="cna-2"),
        pytest.param(_CNA, "3", "751.88", "71.36", "680.52", id="cna-3"),
        pytest.param(_CNA, "4", "793.97", "75.35", "718.62", id="cna-4"),
        pytest.param(_CNA, "5", "838.18", "79.53", "758.65", id="cna-5"),
        pytest.param(_ANCE, "3", "762.33", "72.31", "690.02", id="ance-3"),
        pytest.param(_CONFAPI, "1", "537.26", "50.96", "486.30", id="confapi-1"),
        pytest.param(_ANCPL, "3", "759.68", "72.12", "687.56", id="ancpl-3"),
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
