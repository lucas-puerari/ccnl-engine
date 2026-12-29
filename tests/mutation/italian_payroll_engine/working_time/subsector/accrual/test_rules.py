"""The ratei, the ferie and the permits that mature by the hour."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.leave.types import MonthCredit
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.subsector.accrual.rules import (
    hourly_leave,
    ratei_update,
)

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_DRIVERS = load_ccnl("logistica-trasporto-confetra-viaggiante")


def test_the_ratei_change_from_2025() -> None:
    """The share of the days from Monday to Friday, the general rule before."""
    general = _DRIVERS.parameters.accrual_rule
    update = ratei_update(general, _CLAUSE)
    rule = update["accrual_rule"]

    assert set(update) == {"accrual_rule"}
    assert getattr(rule, "comparison") is AccrualComparison.WEEKDAYS_SHARE  # noqa: B009
    assert getattr(rule, "valid_from") == date(2025, 1, 1)  # noqa: B009
    assert getattr(rule, "previous") == general  # noqa: B009
    assert getattr(rule, "provenance") == _CLAUSE  # noqa: B009
    assert ratei_update(general, None) == {}


def test_the_leave_matures_by_the_hour_but_the_patron_day() -> None:
    """Every permit and the ferie; the patron permits accrue on their day."""
    assert _DRIVERS.work_rules is not None
    leave = _DRIVERS.work_rules.leave_rules
    changed = hourly_leave(leave, _CLAUSE)

    assert leave is not None
    assert changed is not None
    assert changed.ferie_accrual is not None
    assert changed.ferie_accrual.month_credit is MonthCredit.WEEKDAYS_SHARE
    assert any(p.patron_day for p in changed.permits)
    assert [p.month_credit for p in changed.permits] == [
        old.month_credit if old.patron_day else MonthCredit.WEEKDAYS_SHARE
        for old in leave.permits
    ]


@pytest.mark.parametrize("clause", [None, _CLAUSE])
def test_nothing_changes_without_rules_or_a_clause(
    clause: RuleProvenance | None,
) -> None:
    """No leave rules, or no clause: what was there stays."""
    assert _DRIVERS.work_rules is not None
    leave = _DRIVERS.work_rules.leave_rules

    assert hourly_leave(None, clause) is None
    assert hourly_leave(leave, None) is leave


def test_leave_rules_without_ferie() -> None:
    """The permits change, the ferie stay unset."""
    assert _DRIVERS.work_rules is not None
    leave = _DRIVERS.work_rules.leave_rules
    assert leave is not None
    changed = hourly_leave(leave.model_copy(update={"ferie_accrual": None}), _CLAUSE)

    assert changed is not None
    assert changed.ferie_accrual is None


@pytest.mark.parametrize(
    "flags",
    [
        {"absences_by_day": True, "parental_leave_unserved": True},
        {"unpaid_days_unserved": True},
    ],
    ids=["by-day", "unserved"],
)
def test_a_justified_absence_matures_the_permits(flags: dict[str, bool]) -> None:
    """The rules on the absences without pay go, those of the patron day stay."""
    assert _DRIVERS.work_rules is not None
    leave = _DRIVERS.work_rules.leave_rules
    assert leave is not None
    permits = tuple(p.model_copy(update=flags) for p in leave.permits)
    changed = hourly_leave(leave.model_copy(update={"permits": permits}), _CLAUSE)

    assert changed is not None
    assert {p.patron_day for p in permits} == {False, True}
    for old, new in zip(permits, changed.permits, strict=True):
        if old.patron_day:
            assert new == old
            continue
        assert new.absences_by_day is False
        assert new.parental_leave_unserved is False
        assert new.unpaid_days_unserved is False
