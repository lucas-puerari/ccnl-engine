"""An unknown category blocks the run where the pay itself goes by category.

Confapi PMI and Cooperative ANCPL pay the operai by the hour, with twelve
months, and the impiegati by the month, with fourteen.  A level open to both
is priced by the month when no category is stated: ANCPL level 3 in March
2026, hired on 1 January 2026, whatever the type of contract.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import (
    once_per_category,
    pay_category_issue,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_PMI, _ANCPL = "edilizia-pmi-confapi-aniem", "edilizia-cooperative-ancpl"
_CODE = "pay_category_unknown"
_END = date(2026, 3, 31)


def _run(
    ccnl: str,
    level: str,
    contract: Permanent | Apprentice,
    category: WorkerCategory | None = None,
    *,
    dismissed: bool = False,
) -> PeriodResult:
    hired = date(2026, 1, 1)
    period = EmploymentPeriod(hired)
    if dismissed:
        period = EmploymentPeriod(
            hired, _END, ended_by=TerminationCause.DISMISSAL, just_cause=False
        )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=_END,
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=category,
                contract_type=contract,
                employment_period=period,
                seniority=new_hire(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(_END),) if dismissed else ()
            ),
        )
    )


def _asking(result: PeriodResult) -> list[tuple[str, CalculationStatus]]:
    return [(i.code, i.status) for i in result.issues if i.fact == "category"]


@pytest.mark.parametrize(
    ("ccnl", "level", "contract"),
    [
        (_PMI, "3", Permanent()),
        (_ANCPL, "3", Permanent()),
        (_ANCPL, "3", Apprentice(2)),
    ],
    ids=["confapi", "ancpl", "ancpl-app"],
)
def test_the_run_without_a_category_is_incomplete(
    ccnl: str, level: str, contract: Permanent | Apprentice
) -> None:
    """One issue for the fact, on the net pay and on the employer cost."""
    result = _run(ccnl, level, contract)

    assert _asking(result) == [(_CODE, CalculationStatus.INCOMPLETE)]
    blockers = [b for b in result.blockers if b.detail == "category"]
    assert [b.feature for b in blockers] == ["base_salary"]
    assert not result.is_net_pay_payable
    assert not result.is_employer_cost_complete


def test_the_tracks_of_the_pmi_ask_for_the_category() -> None:
    """Level 3 is the group 2 of the operai and the group 3 of the impiegati."""
    with pytest.raises(MissingRequiredFactError, match="category"):
        _run(_PMI, "3", Apprentice(2))


def test_the_fund_and_the_rate_do_not_ask_again() -> None:
    """CNA level 5: the fund and the INPS rate go by category too."""
    result = _run("edilizia-artigianato-cna", "5", Permanent())

    assert _asking(result) == [(_CODE, CalculationStatus.INCOMPLETE)]


def test_the_notice_does_not_ask_again() -> None:
    """A dismissal without a category: one issue, no indemnity computed."""
    result = _run(_PMI, "3", Permanent(), dismissed=True)

    assert _asking(result) == [(_CODE, CalculationStatus.INCOMPLETE)]
    assert not [i for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_a_stated_category_raises_nothing(category: WorkerCategory) -> None:
    """The operaio and the impiegato each have their own pay."""
    assert _asking(_run(_ANCPL, "3", Permanent(), category)) == []


def test_a_level_that_fixes_the_category_raises_nothing() -> None:
    """ANCE level 2 is of the operai: nothing to ask."""
    assert _asking(_run("edilizia-ance", "2", Permanent())) == []


def test_a_pay_common_to_the_categories_keeps_its_own_issues() -> None:
    """ANCE impiegati level 7: monthly for all, the fund and the rate ask."""
    result = _run("edilizia-ance-impiegati", "7", Permanent())

    assert sorted(code for code, _ in _asking(result)) == [
        "contractual_fund_category_unknown",
        "employer_rate_category_assumed",
    ]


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


_CRAFTS = "metalmeccanico-artigianato"
_STEP_UNKNOWN = "entry_level_category_unknown"


def _sixth(
    category: WorkerCategory | None,
    hired: date,
    month: tuple[int, int],
    started: date | None = None,
) -> PeriodResult:
    """Return the regular run of a sixth-level worker of the craft metalworkers.

    Returns:
        The period result of the run of ``month``.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(*month),
            payment_date=date(*month, 27),
            employment=Employment(
                ccnl_id=_CRAFTS,
                roles=frozenset(),
                level_code="6",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                level_started_on=started,
            ),
            employer=EmployerProfile(headcount=Headcount(8)),
        )
    )


def test_the_months_at_the_level_count_from_the_hire_without_a_start() -> None:
    """Hired on 16 November 2024, 23 months by 31 October 2026, inside 12 to 24.

    Without a start at the level, the hire date starts the count: the step
    by category is open, so the unknown category is asked.
    """
    result = _sixth(None, date(2024, 11, 16), (2026, 10))

    assert _STEP_UNKNOWN in {i.code for i in result.issues}


def test_the_months_at_the_level_count_from_its_start() -> None:
    """Hired on 1 December 2022 (46 months) but at the level since 16 November 2024.

    The 23 months at the level by 31 October 2026 are inside 12 to 24, so the
    step by category is open and the unknown category is asked.  Counted from
    the hire, the worker would be past the 24 months and would not be asked.
    """
    result = _sixth(None, date(2022, 12, 1), (2026, 10), started=date(2024, 11, 16))

    assert _STEP_UNKNOWN in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("category", "asked"),
    [(None, True), (WorkerCategory.OPERAIO, False), (WorkerCategory.IMPIEGATO, False)],
    ids=["unknown", "operaio", "impiegato"],
)
def test_the_step_is_asked_only_without_a_category(
    category: WorkerCategory | None, asked: bool
) -> None:
    """Inside 12 to 24 months the category decides the pay: asked only if unknown."""
    result = _sixth(category, date(2024, 11, 16), (2026, 10))

    assert (_STEP_UNKNOWN in {i.code for i in result.issues}) is asked
