"""ABI arts. 71 and 72: employer contributions and INPS solidarity."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("bancari-abi")


def _run(
    level: str,
    month: int,
    funds: frozenset[str] | None,
    *,
    run: PayrollRun | None = None,
) -> PeriodResult:
    """Use the stated employer remittance or ordinary January terms.

    Returns:
        The ABI payroll for that month.
    """
    return commercio_run(
        ccnl_id="bancari-abi",
        level_code=level,
        category=WorkerCategory.QUADRO
        if level.startswith("QD")
        else WorkerCategory.IMPIEGATO,
        month=month,
        run=run,
        employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )


@pytest.mark.parametrize("level", ["QD3", "QD4", "3A1"])
def test_confirmed_quadro_health_fund_posts_only_employer_cost(level: str) -> None:
    """EUR 361.52 plus EUR 36.15 costs EUR 397.67 for the two covered grades."""
    plain = _run(level, 3, frozenset())
    covered = _run(level, 3, frozenset({"quadro_health"}))
    posts = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in covered.pay_items
        if i.item_id.startswith("quadro_health_")
    }
    expected = (
        {"er": Decimal("361.52"), "solidarity": Decimal("36.15")}
        if level.startswith("QD")
        else {}
    )
    assert posts == expected
    assert covered.period_employer_cost - plain.period_employer_cost == sum(
        expected.values(), Decimal(0)
    )
    assert covered.period_gross == plain.period_gross
    assert covered.period_net == plain.period_net


def test_leaving_quadro_health_enabled_does_not_repeat_the_annual_cost() -> None:
    """The EUR 397.67 March cost cannot post in adjustments or other months."""
    funds = frozenset({"quadro_health"})
    for month in (4, 12):
        stated = _run("QD4", month, funds)
        assert (
            stated.period_employer_cost
            == _run("QD4", month, frozenset()).period_employer_cost
        )
        assert not any(
            item.item_id.startswith("quadro_health_") for item in stated.pay_items
        )

    adjustment = _run("QD4", 3, funds, run=PayrollRun.adjustment(2026, 3))
    assert not any(
        item.item_id.startswith("quadro_health_") for item in adjustment.pay_items
    )


def test_long_term_care_posts_in_january() -> None:
    """January costs EUR 100 plus EUR 10 only; February costs zero."""
    january = _run("3A1", 1, None)
    february = _run("3A1", 2, None)
    assert {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in january.pay_items
        if i.item_id.startswith("casdic_long_term_care_")
    } == {"er": Decimal(100), "solidarity": Decimal(10)}
    assert not any(
        i.item_id.startswith("casdic_long_term_care_") for i in february.pay_items
    )
    control = _run("3A1", 1, frozenset())
    assert january.period_employer_cost - control.period_employer_cost == 110
    assert january.period_gross == control.period_gross
    assert january.period_net == control.period_net
