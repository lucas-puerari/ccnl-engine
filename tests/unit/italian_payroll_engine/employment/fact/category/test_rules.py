"""An unknown category blocks the run where the pay itself goes by category.

Confapi PMI and Cooperative ANCPL pay the operai by the hour, with twelve
months, and the impiegati by the month, with fourteen.  A level open to both
is priced by the month when no category is stated: ANCPL level 3 in March
2026, hired on 1 January 2026, whatever the type of contract.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import (
    once_per_category,
    pay_category_issue,
)

_PMI, _ANCPL = "edilizia-pmi-confapi-aniem", "edilizia-cooperative-ancpl"
_CODE = "pay_category_unknown"


@pytest.mark.parametrize("dropped", ["hourly_pay", "additional_months_by_category"])
def test_either_rule_is_enough(dropped: str) -> None:
    """The hourly pay alone or the months alone make the pay go by category."""
    ccnl = load_ccnl(_ANCPL)
    empty: dict[str, object] = {"hourly_pay": None, "additional_months_by_category": {}}
    one = ccnl.parameters.model_copy(update={dropped: empty[dropped]})
    none = ccnl.parameters.model_copy(update=empty)

    issue = pay_category_issue(ccnl.model_copy(update={"parameters": one}), None)

    assert issue is not None
    assert issue.message.startswith("the CCNL sets the pay (by the hour")
    assert issue.message.endswith("state Employment.category")
    bare = ccnl.model_copy(update={"parameters": none})
    assert pay_category_issue(bare, None) is None


def test_hourly_rates_by_role_do_not_ask_for_the_category() -> None:
    """Turismo pays some roles by the hour: no category is involved."""
    assert pay_category_issue(load_ccnl("turismo-federalberghi"), None) is None


def _issue(code: str, fact: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability="base_salary",
        message="x",
        status=CalculationStatus.INCOMPLETE,
        fact=fact,
    )


def test_the_other_facts_keep_their_issues_and_order() -> None:
    """Only the issues on the category fall, and only beside the one on the pay."""
    roles, rate = _issue("roles_unknown", "roles"), _issue("rate", "category")
    pay = _issue(_CODE, "category")

    assert once_per_category((roles, rate, pay)) == (roles, pay)
    assert once_per_category((roles, rate)) == (roles, rate)
