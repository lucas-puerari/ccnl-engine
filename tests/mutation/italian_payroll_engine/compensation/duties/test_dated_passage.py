"""Dated duty thresholds and eligibility without payroll program fixtures."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.duties.models import PassageTerm, SplitPassage
from italian_payroll_engine.compensation.duties.rules import (
    _duty_boundaries,
    _eligible_minimum,
    clause_of,
)
from italian_payroll_engine.compensation.duties.services import (
    _by_destination,
    _covered,
    _in_a_row,
    _passage,
    _split,
    duties_issues,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import HigherDuties
from italian_payroll_engine.run.models import RunKind
from tests.mutation.italian_payroll_engine.compensation.duties.test_rules import (
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.duties.models import HigherDutiesPay
    from italian_payroll_engine.period.context.services import RunContext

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


@pytest.mark.parametrize(
    ("end", "today", "expected"),
    [
        (date(2026, 2, 2), date(2026, 2, 2), True),
        (date(2026, 2, 1), date(2026, 2, 2), False),
        (None, date(2026, 2, 1), False),
        (None, date(2026, 2, 2), True),
    ],
)
def test_consecutive_service_reaches_the_last_required_day(
    end: date | None, today: date, expected: bool
) -> None:
    """One January month and two February days are complete on 2 February."""
    duty = HigherDuties("5", date(2026, 1, 1), end)
    reached = _in_a_row(1, 2, (duty,), today)
    assert (None if reached is None else reached[0]) is (duty if expected else None)


def test_destination_uses_a_default_and_can_skip_an_unrated_destination() -> None:
    """Exactly one month on the second destination is enough by 28 February."""
    other = HigherDuties("4", date(2026, 1, 1), date(2026, 1, 15))
    duty = HigherDuties("5", date(2026, 2, 1), date(2026, 2, 28))
    term = PassageTerm(months=1, within_months=2)
    for key in ("default", "5"):
        reached = _by_destination({key: term}, (other, duty), date(2026, 2, 28))
        assert reached is not None
        assert reached[0] is duty


def test_destination_does_not_count_days_before_the_window() -> None:
    """27 days fall in February and March, not 29 with 30-31 January."""
    periods = (
        HigherDuties("5", date(2026, 1, 30), date(2026, 2, 14)),
        HigherDuties("5", date(2026, 3, 1), date(2026, 3, 13)),
    )
    assert (
        _by_destination(
            {"5": PassageTerm(months=1, within_months=2)}, periods, date(2026, 3, 31)
        )
        is None
    )


@pytest.mark.parametrize(("one_more", "expected"), [(False, False), (True, True)])
def test_accumulated_service_must_exceed_the_window_threshold(
    one_more: bool, expected: bool
) -> None:
    """February 1-14 plus March 1-14 is 28; the extra March day makes 29."""
    first = HigherDuties("5", date(2026, 2, 1), date(2026, 2, 14))
    latest = HigherDuties("5", date(2026, 3, 1), date(2026, 3, 15 if one_more else 14))
    rule = SplitPassage(above_months=1, within_months=2)
    reached = _split(rule, (first, latest), date(2026, 3, 31))
    assert (None if reached is None else reached[0]) is (latest if expected else None)


def test_coverage_counts_one_day_but_does_not_select_an_adjacent_assignment() -> None:
    """31 March contributes; April 1 neither adds a day nor becomes latest."""
    last = date(2026, 3, 31)
    held = HigherDuties("5", last, last)
    after = HigherDuties("4", date(2026, 4, 1))
    assert _covered(_START, last, (held, after)) == (1, held)


@pytest.mark.parametrize(
    ("replacement", "section", "dated", "expected"),
    [
        (None, True, True, True),
        (False, True, False, True),
        (True, True, True, False),
        (False, False, True, False),
    ],
)
def test_notice_uses_the_section_and_end_of_the_run(
    replacement: bool | None, section: bool, dated: bool, expected: bool
) -> None:
    """March 1-31 completes one month; a substitute never qualifies."""
    work = _CCNL.work_rules
    assert work is not None
    special = work.higher_duties_by_role["sugar_industry"].model_copy(
        update={
            "passage_terms": {"5": PassageTerm(months=1, within_months=2)}
            if dated
            else {},
            "passage_months": None if dated else 1,
        }
    )
    ccnl = _CCNL.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "higher_duties_by_role": {"sugar_industry": special},
                }
            )
        }
    )
    duty = HigherDuties("5", _START, None, replacement)
    request = _request(
        duty, roles=frozenset({"sugar_industry"}) if section else frozenset()
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl),
            request=request,
            run_kind=RunKind.REGULAR,
        ),
    )
    issues = duties_issues(ctx)
    if expected:
        (issue,) = issues
        assert (issue.code, issue.status, issue.cause, issue.blocks) == (
            "higher_duties_passage_reached",
            CalculationStatus.FINAL,
            IssueCause.CONDITION,
            False,
        )
        assert issue.source is special.provenance.location
    else:
        assert issues == ()


@pytest.mark.parametrize("excluded", [False, True])
def test_a_long_assignment_does_not_override_the_clause_scope(
    clause: HigherDutiesPay, *, excluded: bool
) -> None:
    """Twelve months qualify in time only, not without a rule in scope."""
    work = _CCNL.work_rules
    assert work is not None
    outside = clause.model_copy(
        update={
            "excluded_roles": frozenset({"sugar_industry"}),
            "passage_months": 1,
        }
    )
    work = work.model_copy(
        update={
            "higher_duties": outside if excluded else None,
            "higher_duties_by_role": {},
        }
    )
    ccnl = _CCNL.model_copy(update={"work_rules": work})
    request = _request(
        HigherDuties("5", date(2025, 3, 1), replaces_absent=False),
        roles=frozenset({"sugar_industry"}),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl),
            request=request,
            run_kind=RunKind.REGULAR,
        ),
    )
    assert duties_issues(ctx) == ()
