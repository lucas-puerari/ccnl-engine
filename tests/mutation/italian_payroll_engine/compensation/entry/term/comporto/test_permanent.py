"""Direct boundaries of the permanent entry-pay comporto selection."""

from datetime import date

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.term.comporto.rules import (
    with_permanent_comporto,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_BASE = load_ccnl("legno-lapidei-artigianato-confartigianato")
_DATE = date(2026, 3, 1)
_HIRE = date(2023, 1, 1)
_ACTIVE = Permanent(entry_pay=True, entry_pay_clause="reinsertion")


def _wood() -> CCNL:
    result, _ = with_subsector(_BASE, "legno", WorkerCategory.OPERAIO, level_code="D")
    return result


def test_permanent_selection_and_full_contract_window() -> None:
    """The selected clause replaces the ordinary 365-day window."""
    ccnl = _wood()
    result = with_permanent_comporto(ccnl, _ACTIVE, _HIRE, _DATE, "D")
    assert result.work_rules is not None
    assert result.work_rules.sickness_rules is not None
    rules = result.work_rules.sickness_rules
    assert rules.max_duration_days == 70
    assert [(w.comporto_days, w.window_months) for w in rules.comporto_windows] == [
        (70, 40)
    ]
    assert result is not ccnl


def test_unselected_and_missing_rules_leave_the_agreement_unchanged() -> None:
    """An absent clause, sickness rule, or eligible level changes nothing."""
    ccnl = _wood()
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.sickness_rules is not None
    rule = ccnl.entry_pay
    assert rule is not None
    assert rule.alternative is not None
    for contract in (
        object(),
        Permanent(),
        Permanent(entry_pay=True),
        Permanent(entry_pay=True, entry_pay_clause="missing"),
    ):
        assert with_permanent_comporto(ccnl, contract, _HIRE, _DATE, "D") is ccnl
    for changed in (
        ccnl.model_copy(update={"entry_pay": None}),
        ccnl.model_copy(
            update={
                "entry_pay": rule.model_copy(
                    update={
                        "alternative": rule.alternative.model_copy(
                            update={"comporto": None}
                        )
                    }
                )
            }
        ),
        ccnl.model_copy(update={"work_rules": None}),
        ccnl.model_copy(
            update={
                "work_rules": ccnl.work_rules.model_copy(
                    update={"sickness_rules": None}
                )
            }
        ),
    ):
        assert with_permanent_comporto(changed, _ACTIVE, _HIRE, _DATE, "D") is changed
    assert with_permanent_comporto(ccnl, _ACTIVE, _HIRE, _DATE, "F") is ccnl


def test_missing_hire_date_is_not_a_rolling_lookback() -> None:
    """Missing dates cannot be mistaken for an ordinary rolling window."""
    with pytest.raises(MissingRequiredFactError, match=r"EmploymentPeriod\.started_on"):
        with_permanent_comporto(_wood(), _ACTIVE, None, _DATE, "D")
