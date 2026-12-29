"""The notice of an employer that does not say its section of the CCNL."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.section.rules import main_subsector_issue

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_MAIN = SimpleNamespace(code="mill", apart={"forge": "annex 1", "kiln": "annex 2"})


def _ctx(main: object, subsector: str | None) -> RunContext:
    meta = SimpleNamespace(main_subsector=main)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=SimpleNamespace(meta=meta)),
            request=SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
        ),
    )


def test_an_unstated_section_gives_a_notice_that_does_not_stop() -> None:
    """It names the section taken, the others and the field to state."""
    issue = main_subsector_issue(_ctx(_MAIN, None))

    assert issue is not None
    assert (issue.code, issue.capability) == ("subsector_default", "base_salary")
    assert issue.status is CalculationStatus.FINAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.message == (
        "the employer states no sub-sector and is priced as 'mill', which is wrong "
        "for the ones with rules of their own (forge: annex 1; kiln: annex 2): an "
        "employer of one of them has to state it in EmployerProfile.subsector; one "
        "of the mill states 'mill'"
    )


@pytest.mark.parametrize(
    ("main", "subsector"), [(_MAIN, "mill"), (_MAIN, "forge"), (None, None)]
)
def test_no_notice_when_there_is_nothing_to_state(
    main: object, subsector: str | None
) -> None:
    """The employer said it, or the CCNL has no main section."""
    assert main_subsector_issue(_ctx(main, subsector)) is None
