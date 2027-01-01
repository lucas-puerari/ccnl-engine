"""An unknown category blocks the run where the pay itself goes by category.

Confapi PMI and Cooperative ANCPL pay the operai by the hour, with twelve
months, and the impiegati by the month, with fourteen.  A level open to both
is priced by the month when no category is stated: ANCPL level 3 in March
2026, hired on 1 January 2026, whatever the type of contract.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.category.rules import (
    once_per_category,
    pay_category_issue,
    step_category_issue,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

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
    assert (issue.code, issue.fact, issue.capability, issue.status) == (
        _CODE,
        "category",
        "base_salary",
        CalculationStatus.INCOMPLETE,
    )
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


@pytest.mark.parametrize(
    ("hire", "level_started_on", "blocked"),
    [
        (date(2025, 4, 1), None, False),
        (date(2025, 3, 1), None, True),
        (date(2025, 2, 1), None, True),
        (date(2024, 4, 1), None, True),
        (date(2024, 3, 1), None, False),
        (date(2024, 2, 1), None, False),
        (date(2024, 3, 1), date(2025, 3, 1), True),
    ],
)
def test_category_only_blocks_when_the_sixth_level_waits_differ(
    hire: date, level_started_on: date | None, *, blocked: bool
) -> None:
    """Art. 17: from level entry (or hire), impiegati wait 12 months, operai 24."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-artigianato",
        level_code="6",
        employment_period=EmploymentPeriod(hire),
        level_started_on=level_started_on,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    issue = step_category_issue(ctx)

    if blocked:
        assert issue is not None
        assert (issue.code, issue.fact, issue.blocks) == (
            "entry_level_category_unknown",
            "category",
            True,
        )
        assert issue.capability == "base_salary"
        assert issue.status is CalculationStatus.INCOMPLETE
        assert (
            "from level 6 to level 5 after 12 months for impiegato, "
            "24 months for operaio" in issue.message
        )
    else:
        assert issue is None
