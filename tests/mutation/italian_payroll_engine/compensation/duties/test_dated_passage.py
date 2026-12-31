"""Dated duty thresholds and eligibility without payroll program fixtures."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.duties.models import PassageTerm
from italian_payroll_engine.compensation.duties.rules import (
    _duty_boundaries,
    _eligible_minimum,
    clause_of,
)
from italian_payroll_engine.compensation.duties.services import (
    _by_destination,
    _passage,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import HigherDuties
from tests.mutation.italian_payroll_engine.compensation.duties.test_rules import (
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.duties.models import HigherDutiesPay

_CCNL = load_ccnl("alimentari-federalimentare")
_START = date(2026, 3, 1)


@pytest.fixture
def clause() -> HigherDutiesPay:
    """Return the standard duties clause used for the policy checks.

    Returns:
        The located agreement rule.
    """
    rule = clause_of(_CCNL)
    assert rule is not None
    return rule


def test_boundaries_include_the_first_paid_replacement_day(
    clause: HigherDutiesPay,
) -> None:
    """Twenty unpaid calendar days are followed by pay on 21 March."""
    open_duty = HigherDuties("5", _START, None, True)
    cut_short = HigherDuties("5", _START, date(2026, 3, 20), True)
    assert _duty_boundaries(open_duty, clause) == (_START, date(2026, 3, 21), None)
    assert _duty_boundaries(cut_short, clause) == (_START, None, date(2026, 3, 21))
    assert _duty_boundaries(open_duty, None) == (_START, _START, None)


def test_a_special_section_takes_the_general_rule_away(
    clause: HigherDutiesPay,
) -> None:
    """The general clause cannot be used directly for a special section."""
    duty = HigherDuties("5", _START, None, True)
    ordinary = HigherDuties("5", _START)
    general = _request(ccnl_id=_CCNL.meta.ccnl_id, level_code="6")
    sugar = _request(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code="6",
        roles=frozenset({"sugar_industry"}),
    )
    with pytest.raises(InvalidInputError, match="a special section"):
        _eligible_minimum(duty, sugar, _CCNL, clause, _START)
    assert _eligible_minimum(duty, general, _CCNL, clause, date(2026, 3, 20)) is None
    minimum = Decimal("1853.19")
    assert _eligible_minimum(duty, general, _CCNL, clause, date(2026, 3, 21)) == minimum
    assert _eligible_minimum(ordinary, general, _CCNL, clause, _START) == minimum


def test_split_assignment_requires_enough_time_at_one_destination() -> None:
    """31 + 15 days reach one month plus 15 days in the Jan-Mar window."""
    january = HigherDuties("5", date(2026, 1, 1), date(2026, 1, 31), False)
    march = HigherDuties("5", date(2026, 3, 1), date(2026, 3, 15), False)
    other = HigherDuties("4", march.started_on, march.ended_on, False)
    outside = HigherDuties("5", date(2025, 12, 1), date(2025, 12, 31), False)
    last = date(2026, 3, 31)
    term = PassageTerm(months=1, extra_days=15, within_months=3)
    assert _by_destination({"5": term}, (january, march), last) == (
        march,
        "46 days in the 3-month window",
    )
    assert _by_destination({"default": term}, (january, other), last) is None
    assert _by_destination({"5": term}, (march, other), last) is None
    # The December assignment is not counted in the accumulated window.
    assert _by_destination({"5": term}, (outside, march), last) is None


def test_a_clause_with_no_term_never_reaches_a_passage(clause: HigherDutiesPay) -> None:
    """A clause that only prices the duties gives no notice, however long they last."""
    priced = clause.model_copy(update={"passage_terms": {}})
    year = HigherDuties("5", date(2026, 1, 1), None, False)
    assert _passage(priced, (year,), date(2026, 12, 31)) is None
    named = {"4": PassageTerm(months=1, within_months=3)}
    assert _by_destination(named, (year,), date(2026, 12, 31)) is None


def test_scoped_premium_difference(clause: HigherDutiesPay) -> None:
    """Select a single section and compare only explicitly listed rates."""
    sugar = clause_of(_CCNL, frozenset({"sugar_industry"}))
    assert sugar is not None
    assert sugar is not clause
    assert sugar.premium_difference("6", "5") == Decimal("3.09")
    assert sugar.premium_difference("5", "6") == 0
    assert sugar.premium_difference("missing", "5") == 0
    assert sugar.premium_difference("5", "missing") == 0
    assert clause_of(_CCNL, frozenset({"unknown"})) is clause
    with pytest.raises(InvalidInputError, match="multiple higher duties sections"):
        clause_of(_CCNL, frozenset({"sugar_industry", "oil_industry"}))
