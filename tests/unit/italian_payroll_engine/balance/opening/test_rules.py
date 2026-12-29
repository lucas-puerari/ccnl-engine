"""Whether the opening state of a run holds the history of the employment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.balance.opening.rules import (
    opening_gap,
    opening_state_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan

_JUNE = PayrollRunId(2026, 6, RunKind.REGULAR)
_JANUARY = PayrollRunId(2026, 1, RunKind.REGULAR)
_ZERO = PeriodState.zero()


def _closed(*months: int) -> PeriodState:
    """Return a state that closed the regular runs of ``months`` of 2026.

    Returns:
        The state, bound to no tax year.
    """
    runs = tuple(PayrollRunId(2026, m, RunKind.REGULAR) for m in months)
    return PeriodState(accrual=EmploymentAccrualState(competence_runs=runs))


@pytest.mark.parametrize(
    ("opening", "run_id", "started_on"),
    [
        pytest.param(_ZERO, _JUNE, date(2026, 6, 15), id="first_run_of_a_hire"),
        pytest.param(
            _closed(1, 2, 3, 4, 5), _JUNE, date(2026, 1, 1), id="chained_from_may"
        ),
        pytest.param(
            _closed(3, 4, 5), _JUNE, date(2026, 3, 15), id="chained_from_the_hire"
        ),
        pytest.param(
            PeriodState(cash=TaxCashState(tax_year=2026)),
            _JANUARY,
            date(2020, 1, 1),
            id="january_after_close_tax_year",
        ),
        pytest.param(
            _ZERO,
            PayrollRunId(2026, 12, RunKind.REGULAR),
            date(2027, 2, 1),
            id="start_after_the_competence_year",
        ),
        pytest.param(
            _ZERO,
            PayrollRunId(2026, 12, RunKind.THIRTEENTH),
            date(2026, 12, 1),
            id="extra_month_of_the_hire_month",
        ),
    ],
)
def test_a_state_that_holds_the_history_has_no_gap(
    opening: PeriodState, run_id: PayrollRunId, started_on: date
) -> None:
    """The first run of a stated start, or a state of every earlier month."""
    assert opening_gap(opening, run_id, started_on) is None
    assert opening_state_issue(opening, run_id, started_on) is None


def test_a_state_built_by_hand_with_carried_obligations_is_a_statement() -> None:
    """Obligations carried into January state what the year before left."""
    plan = RecoveryPlan(
        kind="trattamento_integrativo",
        original_amount=Decimal(160),
        installment_amount=Decimal(20),
        installments_total=8,
        installments_posted=3,
    )
    obligations = EmploymentObligations(
        recoveries=(RecoveryObligation(tax_year=2025, plan=plan),)
    )
    carried = PeriodState(cash=TaxCashState(obligations=obligations))

    assert opening_gap(carried, _JANUARY, date(2020, 1, 1)) is None


@pytest.mark.parametrize(
    ("opening", "run_id", "started_on", "gap"),
    [
        pytest.param(
            _ZERO, _JUNE, date(2026, 1, 1), "months [1, 2, 3, 4, 5]", id="zero_in_june"
        ),
        pytest.param(
            _closed(3, 5), _JUNE, date(2026, 3, 15), "months [4]", id="broken_chain"
        ),
        pytest.param(_closed(1, 2), _JUNE, None, "months [3, 4, 5]", id="no_start"),
        pytest.param(
            _ZERO, _JANUARY, date(2020, 1, 1), "is 2020-01-01", id="cross_year"
        ),
        pytest.param(_ZERO, _JANUARY, None, "is not stated", id="january_no_start"),
        pytest.param(
            PeriodState(history_known=False),
            _JANUARY,
            date(2026, 1, 1),
            "descends from a run",
            id="tainted",
        ),
    ],
)
def test_a_state_that_misses_the_history_has_a_gap(
    opening: PeriodState, run_id: PayrollRunId, started_on: date | None, gap: str
) -> None:
    """A missing month, an unknown earlier year or an inherited gap."""
    found = opening_gap(opening, run_id, started_on)
    issue = opening_state_issue(opening, run_id, started_on)

    assert found is not None
    assert gap in found
    assert issue is not None
    assert issue.fact == "opening_state"
    assert issue.code == "opening_state_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert found in issue.message


def test_a_run_after_a_run_left_out_misses_its_balances() -> None:
    """January without pay rules: February misses it, even closed around it."""
    february = PayrollRunId(2026, 2, RunKind.REGULAR)
    left_out = (_JANUARY, PayrollRunId(2025, 12, RunKind.REGULAR))
    carried = PeriodState(uncomputed_runs=(_JANUARY,))

    gap = opening_gap(_ZERO, february, date(2026, 1, 1), left_out)

    assert gap == (
        "the runs ['2025-12-regular', '2026-01-regular'] were due before it "
        "and were not computed"
    )
    assert opening_gap(carried, february, date(2026, 1, 1)) == (
        "the runs ['2026-01-regular'] were due before it and were not computed"
    )
    issue = opening_state_issue(_ZERO, february, date(2026, 1, 1), left_out)
    assert issue is not None
    assert gap in issue.message


def test_a_run_left_out_later_blocks_only_the_conguaglio() -> None:
    """December left out: November is complete, unless it settles the year."""
    november = PayrollRunId(2026, 11, RunKind.REGULAR)
    later = (
        PayrollRunId(2026, 12, RunKind.THIRTEENTH),
        PayrollRunId(2026, 12, RunKind.REGULAR),
    )
    state = _closed(*range(1, 11))

    assert opening_gap(state, november, date(2026, 1, 1), later) is None
    assert opening_gap(state, november, date(2026, 1, 1), later, settles=True) == (
        "it settles the conguaglio, and the runs ['2026-12-regular', "
        "'2026-12-thirteenth'] of the year were not computed"
    )
    assert opening_gap(state, november, date(2026, 1, 1), settles=True) is None
    issue = opening_state_issue(state, november, date(2026, 1, 1), later, settles=True)
    assert issue is not None
    assert "it settles the conguaglio" in issue.message


def test_the_same_run_left_out_is_not_missing_before_itself() -> None:
    """A run is compared with the runs strictly before it."""
    state = PeriodState(uncomputed_runs=(_JUNE,))

    assert opening_gap(state, _JUNE, date(2026, 6, 1)) is None
    assert opening_gap(state, _JUNE, date(2026, 6, 1), (_JUNE,), settles=True) is None


def test_the_runs_left_out_are_named_before_the_history_flag() -> None:
    """A state that misses January names it, not only the flag it carries."""
    state = PeriodState(history_known=False, uncomputed_runs=(_JANUARY,))

    assert opening_gap(state, _JUNE, date(2026, 1, 1)) == (
        "the runs ['2026-01-regular'] were due before it and were not computed"
    )
