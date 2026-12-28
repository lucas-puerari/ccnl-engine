"""The run reports the open reading of the 65 EUR increment as an issue."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from ccnl_engine.irpef.net.rules import NetIrpef
from ccnl_engine.irpef.services import (
    TRATTAMENTO_INCREMENT_OPEN,
    ULTERIORE_INCOME_UNDECLARED,
    _pay_period,
    trattamento_issues,
    ulteriore_issues,
)
from ccnl_engine.tax_credit.models import TrattamentoIntegrativoRules
from ccnl_engine.tax_credit.recovery.models import InstallmentRun
from ccnl_engine.tax_credit.trattamento_integrativo.rules import resolve_trattamento
from tests.unit.ccnl_engine.builders import make_year_rules

_RULES = make_year_rules().model_copy(
    update={
        "trattamento_integrativo": TrattamentoIntegrativoRules(
            threshold_mid=Decimal(15_000),
            threshold_upper=Decimal(28_000),
            max_amount=Decimal(1200),
        )
    }
)


def _issues(family: Decimal) -> tuple[object, ...]:
    annual = NetIrpef(
        gross=Decimal("4600.00"),
        work_deduction=Decimal("2642.21"),
        family_deductions=family,
        ulteriore=None,
    )
    _, _, _, decisions = resolve_trattamento(
        Decimal(26_000), annual, _RULES, Decimal(0), 12, run=InstallmentRun()
    )
    inp = cast("Any", SimpleNamespace(rules=_RULES))
    irpef = cast("Any", SimpleNamespace(tax=SimpleNamespace(decisions=decisions)))
    return trattamento_issues(inp, irpef)


def test_the_issue_names_a_credit_the_increment_decides() -> None:
    """An excess of 22.21 exists only through the 65.00: the run is incomplete."""
    assert _issues(Decimal(1980)) == (TRATTAMENTO_INCREMENT_OPEN,)


def test_no_issue_when_the_credit_is_capped_anyway() -> None:
    """An excess of 1,542.21 pays the 1,200.00 cap with or without 65.00."""
    assert _issues(Decimal(3500)) == ()


def _ulteriore(
    amount: str, stated_year: int | None, name: str = "ulteriore_detrazione"
) -> tuple[object, ...]:
    component = SimpleNamespace(name=name, amount=Decimal(amount))
    tax = SimpleNamespace(computation=SimpleNamespace(components=(component,)))
    facts = None if stated_year is None else SimpleNamespace(tax_year=stated_year)
    inp = SimpleNamespace(rules=_RULES, position=SimpleNamespace(current_year=facts))
    return ulteriore_issues(cast("Any", inp), cast("Any", SimpleNamespace(tax=tax)))


@pytest.mark.parametrize("stated_year", [None, _RULES.year - 1])
def test_a_due_ulteriore_without_the_facts_of_the_year_is_noticed(
    stated_year: int | None,
) -> None:
    """One cent of ulteriore is enough, and the facts of another year are none."""
    (issue,) = _ulteriore("0.01", stated_year)
    assert issue is ULTERIORE_INCOME_UNDECLARED
    assert ULTERIORE_INCOME_UNDECLARED.blocks is False


def test_no_notice_when_nothing_depends_on_the_other_income() -> None:
    """With the year stated, a nil ulteriore or another credit there is none."""
    assert _ulteriore("80.00", _RULES.year) == ()
    assert _ulteriore("0.00", None) == ()
    assert _ulteriore("80.00", None, "work_deduction") == ()


@pytest.mark.parametrize(
    ("days", "period_days", "share", "family"),
    [
        pytest.param(365, 31, Decimal(31) / 365, "40.00", id="a-month"),
        pytest.param(1, 1, Decimal(1), "40.00", id="one-day-of-work"),
        pytest.param(365, 0, Decimal(0), "0", id="thirteenth"),
        pytest.param(0, 31, Decimal(0), "40.00", id="no-days-in-the-year"),
    ],
)
def test_the_pay_of_a_run_takes_the_deductions_of_its_days(
    days: int, period_days: int, share: Decimal, family: str
) -> None:
    """Of 2,000.00 taxable, 300.00 apart; the dependants of March give 40.00."""
    months = {3: Decimal("40.00")}
    run_family = SimpleNamespace(deductions=SimpleNamespace(of_month=months.get))
    inp = SimpleNamespace(eligible_work_days=days, period_days=period_days, run_month=3)
    taxable = SimpleNamespace(period=Decimal(2000), separate=Decimal(300))
    pay = _pay_period(cast("Any", inp), cast("Any", taxable), cast("Any", run_family))
    assert pay.regular_taxable == Decimal(1700)
    assert pay.separate_taxable == Decimal(300)
    assert pay.day_share == share
    assert pay.family == Decimal(family)


def test_the_pay_of_a_run_without_dependants() -> None:
    """No family facts, no art. 12 deduction of the month."""
    inp = SimpleNamespace(eligible_work_days=365, period_days=31, run_month=3)
    taxable = SimpleNamespace(period=Decimal(2000), separate=Decimal(0))
    pay = _pay_period(cast("Any", inp), cast("Any", taxable), None)
    assert pay.family == 0
