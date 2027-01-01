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


_FEBRUARY = PayrollRunId(2026, 2, RunKind.REGULAR)
_MARCH = PayrollRunId(2026, 3, RunKind.REGULAR)
_NOVEMBER = PayrollRunId(2026, 11, RunKind.REGULAR)
_DECEMBER = PayrollRunId(2026, 12, RunKind.REGULAR)


def test_a_hire_in_an_earlier_year_needs_january_to_be_closed() -> None:
    """Hired in June 2025: the regular runs of 2026 from January are due.

    The state closed February to May 2026, so January is the only month
    missing before the June run.
    """
    gap = opening_gap(_closed(2, 3, 4, 5), _JUNE, date(2025, 6, 1))

    assert gap == "the regular runs of 2026 in months [1] are not closed in it"


def test_the_months_from_the_hire_in_the_year_are_due() -> None:
    """Hired on 15 March 2026: March to May are due before the June run.

    An empty state opens no month, so the three months are the gap.
    """
    gap = opening_gap(_ZERO, _JUNE, date(2026, 3, 15))

    assert gap == "the regular runs of 2026 in months [3, 4, 5] are not closed in it"


def test_the_closed_months_from_the_hire_satisfy_the_chain() -> None:
    """Hired on 15 March 2026 and closed March to May: no month is missing.

    Months before March are not due, and the closed months are not missing.
    """
    assert opening_gap(_closed(3, 4, 5), _JUNE, date(2026, 3, 15)) is None


def test_a_hire_after_the_competence_year_requires_no_month() -> None:
    """Hired on 1 February 2027: no regular month of 2026 is due.

    The December 2026 run is before the hire, so the empty state holds it.
    """
    december = PayrollRunId(2026, 12, RunKind.REGULAR)

    assert opening_gap(_ZERO, december, date(2027, 2, 1)) is None


def test_a_run_due_before_is_named_with_its_id() -> None:
    """January 2026 left out before the February run is the whole gap.

    Hired on 1 January 2026: the state closed nothing, and the January run
    was due before February without balances.
    """
    gap = opening_gap(_ZERO, _FEBRUARY, date(2026, 1, 1), (_JANUARY,))

    assert (
        gap == "the runs ['2026-01-regular'] were due before it and were not computed"
    )
    issue = opening_state_issue(_ZERO, _FEBRUARY, date(2026, 1, 1), (_JANUARY,))
    assert issue is not None
    assert gap in issue.message


def test_the_runs_due_before_are_listed_in_payment_order() -> None:
    """March and January left out, listed as paid: January first.

    Both precede the June run, and the list is sorted by the order of the
    runs, not by the order they were given.
    """
    gap = opening_gap(_ZERO, _JUNE, date(2026, 1, 1), (_MARCH, _JANUARY))

    assert gap == (
        "the runs ['2026-01-regular', '2026-03-regular'] were due before it "
        "and were not computed"
    )


def test_a_fourteenth_left_out_is_not_due_before_the_thirteenth() -> None:
    """Both runs close December 2026 with the same rank in the month.

    The thirteenth and the fourteenth share their rank, so the fourteenth
    left out is not due before the thirteenth.  The state closed January to
    November, so no month is missing either.
    """
    thirteenth = PayrollRunId(2026, 12, RunKind.THIRTEENTH)
    fourteenth = PayrollRunId(2026, 12, RunKind.FOURTEENTH)

    gap = opening_gap(
        _closed(*range(1, 12)), thirteenth, date(2026, 1, 1), (fourteenth,)
    )

    assert gap is None


def test_a_run_left_out_settles_the_conguaglio_gap_only_when_settling() -> None:
    """December 2026 left out before November: the conguaglio names it.

    The state closed January to October 2026 and the run settles the year,
    so the December run of the year is named as a gap.  Without the
    settlement the same state has no gap.
    """
    state = _closed(*range(1, 11))

    gap = opening_gap(state, _NOVEMBER, date(2026, 1, 1), (_DECEMBER,), settles=True)

    assert gap == (
        "it settles the conguaglio, and the runs ['2026-12-regular'] of the "
        "year were not computed"
    )
    issue = opening_state_issue(
        state, _NOVEMBER, date(2026, 1, 1), (_DECEMBER,), settles=True
    )
    assert issue is not None
    assert gap in issue.message


def test_nonregular_run_does_not_close_a_regular_month() -> None:
    """A January thirteenth does not close the January regular run."""
    thirteenth = PayrollRunId(2026, 1, RunKind.THIRTEENTH)
    state = PeriodState(accrual=EmploymentAccrualState(competence_runs=(thirteenth,)))

    assert opening_gap(state, _FEBRUARY, date(2026, 1, 1)) == (
        "the regular runs of 2026 in months [1] are not closed in it"
    )


def test_issue_does_not_settle_by_default() -> None:
    """A later uncovered run is not a gap when no settlement was requested."""
    state = _closed(*range(1, 11))

    assert opening_state_issue(state, _NOVEMBER, date(2026, 1, 1), (_DECEMBER,)) is None


def test_unknown_start_is_named_in_the_gap() -> None:
    """An unstated start and an empty January state leave earlier history unknown."""
    assert opening_gap(_ZERO, _JANUARY, None) == (
        "the start of the employment is not stated, before 2026, and it "
        "carries nothing of an earlier tax year"
    )


def test_unknown_history_is_named_in_the_gap() -> None:
    """A state descending from an incomplete run retains its missing history."""
    state = PeriodState(history_known=False)

    assert opening_gap(state, _JANUARY, date(2026, 1, 1)) == (
        "it descends from a run whose closing state misses the history "
        "(a run opened without it, or a conguaglio without the residence)"
    )


def test_a_state_carrying_a_tax_year_holds_an_earlier_start() -> None:
    """A state bound to tax year 2026 carries the history of 2020 to 2025.

    Hired on 1 January 2020 and opened in January 2026: the bound year is
    history, so there is no gap.
    """
    carried = PeriodState(cash=TaxCashState(tax_year=2026))

    assert opening_gap(carried, _JANUARY, date(2020, 1, 1)) is None


def test_an_earlier_start_with_nothing_carried_is_a_gap() -> None:
    """Hired on 1 January 2020, an empty state opens January 2026.

    Nothing of 2020 to 2025 is carried, so the gap names the start date.
    """
    gap = opening_gap(_ZERO, _JANUARY, date(2020, 1, 1))

    assert gap == (
        "the start of the employment is 2020-01-01, before 2026, and it "
        "carries nothing of an earlier tax year"
    )
