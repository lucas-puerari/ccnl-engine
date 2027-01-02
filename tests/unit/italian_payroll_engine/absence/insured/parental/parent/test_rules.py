"""The top-up of the father apart from the one of the mother."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.parental.parent.rules import (
    parent_issues,
    top_up_of_parent,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import ParentalTopUp
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def _top_up(rate: str) -> ParentalTopUp:
    source = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    return ParentalTopUp(rate=Decimal(rate), provenance=source)


_GENERAL, _FATHER = _top_up("0.3"), _top_up("0.4")
_BOTH = InsuredAbsenceRules(parental=_GENERAL, parental_father=_FATHER)
_ONE = InsuredAbsenceRules(parental=_GENERAL)


@pytest.mark.parametrize(
    ("rules", "by_father", "expected"),
    [
        (_BOTH, True, _FATHER),
        (_BOTH, False, _GENERAL),
        (_BOTH, None, _GENERAL),
        (_ONE, True, _GENERAL),
        (None, True, None),
    ],
)
def test_the_father_has_his_rule_where_the_ccnl_has_one(
    rules: InsuredAbsenceRules | None,
    by_father: bool | None,
    expected: ParentalTopUp | None,
) -> None:
    """Every other leave is under the general one."""
    assert top_up_of_parent(rules, by_father) is expected


def test_an_unstated_parent_is_noticed_on_a_topped_up_day() -> None:
    """The notice names the fact and blocks nothing."""
    (issue,) = parent_issues(_BOTH, None, topped_up=True)

    assert issue.code == "parental_parent_unknown"
    assert issue.capability == "parental_leave"
    assert issue.fact == "taken_by_father"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL pays the father another top-up of the parental leave and "
        "the event does not state taken_by_father: the general one is paid"
    )


@pytest.mark.parametrize(
    ("rules", "by_father", "topped_up"),
    [
        (_BOTH, True, True),
        (_BOTH, False, True),
        (_BOTH, None, False),
        (_ONE, None, True),
        (None, None, True),
    ],
)
def test_no_notice_when_the_parent_changes_nothing(
    rules: InsuredAbsenceRules | None, by_father: bool | None, *, topped_up: bool
) -> None:
    """A stated parent, a run without a top-up, one rule for both, no rule."""
    assert parent_issues(rules, by_father, topped_up=topped_up) == ()
