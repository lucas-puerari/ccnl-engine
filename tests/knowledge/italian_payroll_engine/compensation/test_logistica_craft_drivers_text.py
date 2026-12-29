"""Logistica, a driver hired by a craft firm: two clauses on the same pay.

Art. 11 ter (p. 34) pays a new driver 90, 90 and 95% of the minimo; art. 5 of
the craft section (p. 108) a hire over 29 85, 90, 90, 95 and 95%.  The caller
names the clause; without a name the run pays art. 11 ter and says so.

At C3 in June 2026 the minimo is 1,971.61, the EPA 50.00 and the EDR 10.04, a
scatto 24.79:

- art. 5, first year, 1,971.61 x 0.85 = 1,675.87, the month 1,735.91;
- art. 5, fifth year, x 0.95 = 1,873.03, with two scatti 1,982.65;
- art. 11 ter, first year, 1,834.49.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_NOTICE = "entry_pay_clause_unstated"


def _june(
    clause: str | None, hired: date, subsector: str | None = "artigianato"
) -> PeriodResult:
    """Return the run of June 2026 of a C3 driver on an entry pay.

    Returns:
        The result of the run.
    """
    return commercio_run(
        month=6,
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        level_code="C3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=True, entry_pay_clause=clause),
        employment_period=EmploymentPeriod(hired, None),
        employer=EmployerProfile(headcount=Headcount(12), subsector=subsector),
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_named_craft_clause() -> None:
    """85% in the first year and 95% in the fifth, without a notice."""
    first = _june("craft_art_5", date(2026, 1, 1))

    assert first.period_gross == Decimal("1735.91")
    assert _NOTICE not in {i.code for i in first.issues}
    assert _june("craft_art_5", date(2022, 6, 1)).period_gross == Decimal("1982.65")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_clause_is_asked_with_a_notice() -> None:
    """Not named, the run pays art. 11 ter and the notice does not block."""
    result = _june(None, date(2026, 1, 1))
    notice = next(i for i in result.issues if i.code == _NOTICE)

    assert result.period_gross == Decimal("1834.49")
    assert notice.fact == "entry_pay_clause"
    assert notice.blocks is False


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_other_clause_named() -> None:
    """Art. 11 ter named pays the same as not named, and says nothing."""
    result = _june("art_11_ter", date(2026, 1, 1))

    assert result.period_gross == Decimal("1834.49")
    assert _NOTICE not in {i.code for i in result.issues}


def test_the_craft_clause_is_of_the_craft_firms() -> None:
    """Another firm has art. 11 ter alone: no notice, and art. 5 is refused."""
    result = _june(None, date(2026, 1, 1), subsector=None)

    assert _NOTICE not in {i.code for i in result.issues}
    with pytest.raises(InvalidInputError, match="no entry pay clause 'craft_art_5'"):
        _june("craft_art_5", date(2026, 1, 1), subsector=None)
