"""When a fixed term is extended by its rest and what that changes."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.compensation.rest_extension.rules import (
    extended,
    rests_past_term,
    with_rest_extension,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import FixedTerm, Permanent
from italian_payroll_engine.leave.types import MonthCredit

_FIPE = load_ccnl("pubblici-esercizi-fipe-angem")
_TERM = date(2026, 9, 30)
_HIRED = date(2026, 6, 1)
_SEASONAL = {"seasonal_business": "seasonal"}


def _term(term: date | None = _TERM) -> FixedTerm:
    return FixedTerm(
        renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=term
    )


@pytest.mark.parametrize(
    ("contract", "period", "expected"),
    [
        (_term(), EmploymentPeriod(_HIRED, date(2026, 10, 1)), True),
        (_term(), EmploymentPeriod(_HIRED, _TERM), False),
        (_term(), EmploymentPeriod(_HIRED), False),
        (_term(), None, False),
        (_term(None), EmploymentPeriod(_HIRED, date(2026, 10, 1)), False),
        (Permanent(), EmploymentPeriod(_HIRED, date(2026, 10, 1)), False),
    ],
    ids=["past-term", "at-term", "open", "no-period", "no-term", "permanent"],
)
def test_extended(
    contract: object, period: EmploymentPeriod | None, *, expected: bool
) -> None:
    """Only a fixed term ended past its stated term is extended."""
    assert extended(contract, period) is expected


def test_an_extended_term_accrues_in_26ths() -> None:
    """Art. 127 c. 3: ratei and ferie by 26ths, never below the cumulated days."""
    original = _FIPE.parameters.accrual_rule
    assert original is not None
    before = _FIPE.model_copy(
        update={
            "parameters": _FIPE.parameters.model_copy(
                update={"accrual_rule_by_category": {WorkerCategory.OPERAIO: original}}
            ),
        }
    )
    assert rests_past_term(before, _term(), _SEASONAL)
    ccnl = with_rest_extension(
        before, _term(), EmploymentPeriod(_HIRED, date(2026, 10, 3)), _SEASONAL
    )

    rule = ccnl.parameters.accrual_rule
    assert rule is not None
    assert rule.comparison is AccrualComparison.WORKING_DAYS_26_OR_CUMULATED
    assert rule.min_days is None
    assert rule.provenance == _FIPE.work_rules.time_supplements.rest_extension_26ths  # type: ignore[union-attr]
    assert ccnl.parameters.accrual_rule_by_category == {}
    ferie = ccnl.work_rules.leave_rules.ferie_accrual  # type: ignore[union-attr]
    assert ferie is not None
    assert ferie.month_credit is MonthCredit.TWENTY_SIXTHS_OR_CUMULATED
    permits = ccnl.work_rules.leave_rules.permits  # type: ignore[union-attr]
    assert permits == _FIPE.work_rules.leave_rules.permits  # type: ignore[union-attr]


def test_a_term_not_extended_keeps_the_ccnl() -> None:
    """A term ended on time keeps the rule of the CCNL."""
    period = EmploymentPeriod(_HIRED, _TERM)
    assert with_rest_extension(_FIPE, _term(), period, _SEASONAL) is _FIPE


def test_a_ccnl_without_the_clause_is_kept() -> None:
    """A CCNL without the clause keeps its own rule."""
    turismo = load_ccnl("turismo-federalberghi")
    period = EmploymentPeriod(_HIRED, date(2026, 10, 3))
    assert not rests_past_term(turismo, _term(), _SEASONAL)
    assert with_rest_extension(turismo, _term(), period, _SEASONAL) is turismo


@pytest.mark.parametrize("level", ["work_rules", "time_supplements"])
def test_a_ccnl_without_the_rules_is_kept(level: str) -> None:
    """A CCNL without work rules or time supplements has no clause."""
    work = _FIPE.work_rules
    assert work is not None
    bare = _FIPE.model_copy(
        update={
            "work_rules": None
            if level == "work_rules"
            else work.model_copy(update={"time_supplements": None})
        }
    )
    period = EmploymentPeriod(_HIRED, date(2026, 10, 3))
    assert not rests_past_term(bare, _term(), _SEASONAL)
    assert with_rest_extension(bare, _term(), period, _SEASONAL) is bare


@pytest.mark.parametrize("ferie", [False, True], ids=["no-ferie-rule", "no-leave"])
def test_without_a_ferie_rule_only_the_ratei_change(*, ferie: bool) -> None:
    """Without a ferie rule only the extra-month ratei change."""
    work = _FIPE.work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = (
        None if ferie else work.leave_rules.model_copy(update={"ferie_accrual": None})
    )
    bare = _FIPE.model_copy(
        update={"work_rules": work.model_copy(update={"leave_rules": leave})}
    )
    period = EmploymentPeriod(_HIRED, date(2026, 10, 3))

    ccnl = with_rest_extension(bare, _term(), period, _SEASONAL)

    assert ccnl.work_rules == bare.work_rules
    assert ccnl.parameters.accrual_rule is not None
    assert (
        ccnl.parameters.accrual_rule.comparison
        is AccrualComparison.WORKING_DAYS_26_OR_CUMULATED
    )


@pytest.mark.parametrize(
    ("contract", "options"),
    [
        (_term(), {}),
        (_term(), {"seasonal_business": "ordinary"}),
        (FixedTerm(renewals=0, term_ends_on=_TERM), _SEASONAL),
    ],
    ids=["default-business", "ordinary-business", "not-seasonal"],
)
def test_only_a_seasonal_worker_of_a_seasonal_business_is_extended(
    contract: FixedTerm, options: dict[str, str]
) -> None:
    """Art. 127: "lavoratori stagionali in aziende di stagione"."""
    period = EmploymentPeriod(_HIRED, date(2026, 10, 3))
    assert not rests_past_term(_FIPE, contract, options)
    assert with_rest_extension(_FIPE, contract, period, options) is _FIPE
