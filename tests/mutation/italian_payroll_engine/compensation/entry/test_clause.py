"""Two entry pay clauses of one CCNL, told apart by a name."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.compensation.entry.rules import entry_level
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.working_time.subsector.models import SubsectorRules

_PERIODS = (UnderClassificationPeriod(months_from=0, months_until=12, levels_below=1),)
_CRAFT = EntryPay(periods=_PERIODS, clause="craft")
_BOTH = EntryPay(periods=_PERIODS, clause="general", alternative=_CRAFT)
_HIRED = date(2026, 1, 1)


def test_a_clause_is_found_by_its_name() -> None:
    """No name takes the first; an unknown one finds none."""
    assert _BOTH.named(None) is _BOTH
    assert _BOTH.named("general") is _BOTH
    assert _BOTH.named("craft") is _CRAFT
    assert _BOTH.named("other") is None
    assert _CRAFT.named("general") is None


@pytest.mark.parametrize(("first", "second"), [(None, "b"), ("a", None), ("a", "a")])
def test_two_clauses_need_two_names(first: str | None, second: str | None) -> None:
    """A missing or a repeated name is refused."""
    other = EntryPay(periods=_PERIODS, clause=second)
    with pytest.raises(ValidationError, match="error, two entry pay clauses need a"):
        EntryPay(periods=_PERIODS, clause=first, alternative=other)


def test_the_sub_sector_adds_or_replaces_a_clause() -> None:
    """Its own entry pay replaces the CCNL's, a second one stands beside it."""
    general = EntryPay(periods=_PERIODS, clause="general")

    beside = SubsectorRules(other_entry_pay=_CRAFT).entry_pay_beside(general)

    assert beside == _BOTH
    assert SubsectorRules(entry_pay=_CRAFT).entry_pay_beside(general) is _CRAFT
    assert SubsectorRules(other_entry_pay=_CRAFT).entry_pay_beside(None) is None
    assert SubsectorRules().entry_pay_beside(general) == general


def test_an_unknown_clause_is_refused_by_name() -> None:
    """The error names the CCNL and the clause, or the CCNL alone without one."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    level = ccnl.level_by_code("3")
    for clause, tail in ((None, "entry pay"), ("craft", "entry pay clause 'craft'")):
        with pytest.raises(InvalidInputError) as caught:
            entry_level(ccnl, level, True, _HIRED, _HIRED, clause)
        assert str(caught.value).endswith(f"logistica-trasporto-confetra has no {tail}")
    two = ccnl.model_copy(update={"entry_pay": _BOTH})
    assert entry_level(two, level, True, _HIRED, _HIRED, "craft").code != "3"


def test_a_clause_needs_the_entry_pay() -> None:
    """A name without the entry pay, or a blank one, is refused."""
    with pytest.raises(InvalidInputError) as alone:
        Permanent(entry_pay_clause="craft")
    with pytest.raises(InvalidInputError) as blank:
        Permanent(entry_pay=True, entry_pay_clause=" ")
    for caught in (alone, blank):
        assert caught.value.field == "Permanent.entry_pay_clause"
        assert caught.value.feature == "employment_facts"
    assert "None without entry_pay" in str(alone.value)
    assert Permanent(entry_pay=True, entry_pay_clause="craft").entry_pay
    assert Permanent().entry_pay_clause is None
