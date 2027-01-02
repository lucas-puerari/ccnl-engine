"""The notice of a quattordicesima that depends on the size of the firm."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.fourteenth.rules import (
    fourteenth_headcount_issue,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_SIZED = SimpleNamespace(additional_months_by_headcount=("a band",))
_WHOLE = SimpleNamespace(additional_months_by_headcount=())
_WORK = SimpleNamespace(subsector_rules={"oil": _SIZED, "sugar": _WHOLE})


def _ctx(
    *,
    subsector: str | None = "oil",
    kind: RunKind = RunKind.FOURTEENTH,
    settled: tuple[ExtraMonthKind, ...] = (),
    work: object = _WORK,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=SimpleNamespace(work_rules=work)),
            request=SimpleNamespace(
                employer=SimpleNamespace(
                    subsector=subsector, headcount=SimpleNamespace(value=10)
                )
            ),
            run_kind=kind,
            settlements=tuple(SimpleNamespace(kind=k) for k in settled),
        ),
    )


def test_the_notice_says_which_employees_the_clause_counts() -> None:
    """It does not stop the payment and asks nothing of the headcount."""
    issue = fourteenth_headcount_issue(_ctx())

    assert issue is not None
    assert (issue.code, issue.capability) == ("fourteenth_by_headcount", "base_salary")
    assert issue.status is CalculationStatus.FINAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.fact is None
    assert issue.blocks is False
    assert issue.message == (
        "the quattordicesima follows the size of the firm, read from the 10 employees "
        "of EmployerProfile.headcount; the clause counts only the permanent ones in "
        "service on 1 January, and a firm where they fall in another band owes the "
        "share of that band"
    )


def test_an_end_that_pays_the_ratei_has_the_notice() -> None:
    """The ratei of the quattordicesima follow the size too."""
    both = (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH)
    assert fourteenth_headcount_issue(_ctx(kind=RunKind.REGULAR, settled=both))


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(kind=RunKind.REGULAR),
        _ctx(kind=RunKind.REGULAR, settled=(ExtraMonthKind.THIRTEENTH,)),
        _ctx(kind=RunKind.THIRTEENTH),
        _ctx(subsector="sugar"),
        _ctx(subsector=None),
        _ctx(work=None),
    ],
    ids=["month", "thirteenth-ratei", "thirteenth", "whole", "unstated", "no-rules"],
)
def test_no_notice_where_the_size_changes_nothing(ctx: RunContext) -> None:
    """A run without a quattordicesima, or one of a fixed measure."""
    assert fourteenth_headcount_issue(ctx) is None
