"""Who is asked whether a pay element of a past time is kept."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.legacy_element.rules import (
    legacy_element_issue,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.limitation.scope.models import (
    LimitationFacts,
    LimitationScope,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(1987, 2, 5)
_LATER = date(1987, 2, 6)
_PAPER = SenioritySource.EMPLOYER_RECORDS


def _ctx(
    since: date | None,
    hired: date | None,
    *,
    level: str = "F",
    keeps: bool | None = None,
    levels: frozenset[str] | None = frozenset({"F"}),
) -> RunContext:
    plain = SimpleNamespace(applies_when=LimitationScope(), summary="other")
    kept = SimpleNamespace(
        applies_when=LimitationScope(levels=levels, hired_by=_DAY), summary="why"
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                seniority=None if since is None else SeniorityFact.since(since, _PAPER),
                employment_period=None
                if hired is None
                else EmploymentPeriod(hired, None),
                legacy_pay_element=keeps,
            ),
            contract=SimpleNamespace(
                level=SimpleNamespace(code=level),
                ccnl=SimpleNamespace(limitations=(plain, kept)),
            ),
        ),
    )


@pytest.mark.parametrize("hired", [None, _LATER])
def test_the_fact_is_asked_when_the_seniority_alone_reaches_back(
    hired: date | None,
) -> None:
    """The message says the day, the field to state and what the element is."""
    issue = legacy_element_issue(_ctx(_DAY, hired))

    assert issue is not None
    assert issue.code == "legacy_pay_element_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == "legacy_pay_element"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.message == (
        "the recognised seniority starts by 1987-02-05 and the employment does not: "
        "whether the worker keeps a pay element of that time is not known; state "
        "Employment.legacy_pay_element. why"
    )
    assert legacy_element_issue(_ctx(_DAY, hired, levels=None)) is not None


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(None, _LATER),
        _ctx(_LATER, _LATER),
        _ctx(_DAY, _DAY),
        _ctx(_DAY, _LATER, level="D"),
        _ctx(_DAY, _LATER, keeps=False),
        _ctx(_DAY, _LATER, keeps=True),
    ],
    ids=["no-seniority", "later", "hired-by-the-day", "level", "no", "yes"],
)
def test_nothing_is_asked_when_it_is_known(ctx: RunContext) -> None:
    """The limitation answers for who was hired by the day."""
    assert legacy_element_issue(ctx) is None


@pytest.mark.parametrize(
    ("hired", "keeps", "concerned"),
    [
        (_DAY, None, True),
        (_LATER, None, False),
        (None, None, False),
        (_DAY, False, False),
        (_LATER, True, True),
        (None, True, True),
    ],
)
def test_the_scope_of_who_was_hired_by_a_day(
    hired: date | None, *, keeps: bool | None, concerned: bool
) -> None:
    """The stated fact decides, else the hire date."""
    facts = LimitationFacts(
        ccnl_id="x",
        as_of=date(2026, 9, 1),
        contract_type="permanent",
        level_code="F",
        worker_category=None,
        run_kind="regular",
        seniority_months=None,
        applicable=frozenset(),
        hired_on=hired,
        legacy_pay_element=keeps,
    )

    assert LimitationScope(hired_by=_DAY).matches(facts) is concerned
    assert LimitationScope().matches(facts)


@pytest.mark.parametrize(
    ("held", "concerned"),
    [
        (frozenset(), False),
        (frozenset({"caposquadra"}), False),
        (frozenset({"caposquadra", "custode"}), True),
    ],
    ids=["unstated", "other", "one-of-them"],
)
def test_the_scope_of_a_role(held: frozenset[str], *, concerned: bool) -> None:
    """A role not stated is not concerned."""
    facts = LimitationFacts(
        ccnl_id="x",
        as_of=date(2026, 9, 1),
        contract_type="permanent",
        level_code="1",
        worker_category=None,
        run_kind="regular",
        seniority_months=None,
        applicable=frozenset(),
        roles=held,
    )

    scope = LimitationScope(roles=frozenset({"custode", "usciere"}))
    assert scope.matches(facts) is concerned
    assert LimitationScope().matches(facts)
