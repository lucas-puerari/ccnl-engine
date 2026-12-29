"""2014 signed CCNL art. 83 (wood, PDF p. 68), art. 101 (stone, p. 74).

An impiegato whose prevalent duty handles collections and payments with
responsibility for errors (including financial errors) gets 6% of contractual
minimum plus contingenza. This oracle ASSUMES the 2024 tabellare contains the
whole base; the pages do not establish merger. October 2026 wood D
EUR 1,674.71 x 6% = EUR 100.48; stone 5 EUR 1,762.71 x 6% = EUR 105.76.
The caller attests eligibility; F and stone 7 are only operai.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "sector", "amount"),
    [("D", "legno", "100.48"), ("5", "lapidei", "105.76")],
)
def test_cash_handling_is_six_percent_for_eligible_clerk(
    level: str, sector: str, amount: str
) -> None:
    """The two sector-specific salary ladders give different amounts."""
    employer = EmployerProfile(headcount=Headcount(10), subsector=sector)
    paid = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=11,
        employer=employer,
        roles=frozenset({"maneggio_denaro"}),
    )
    ordinary = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=11,
        employer=employer,
    )
    assert amounts(paid, "allowance_maneggio_denaro") == [Decimal(amount)]
    assert amounts(ordinary, "allowance_maneggio_denaro") == []


@pytest.mark.parametrize(("level", "sector"), [("D", "legno"), ("5", "lapidei")])
def test_cash_role_does_not_make_an_operaio_an_eligible_impiegato(
    level: str, sector: str
) -> None:
    """Arts. 83/101 pp. 68/74 reserve the 6% to a qualified clerk."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        month=11,
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
        roles=frozenset({"maneggio_denaro"}),
    )
    assert amounts(result, "allowance_maneggio_denaro") == []
