"""The termination state names runs only."""

from __future__ import annotations

import pytest

from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId, RunKind

_MARCH = PayrollRunId(2026, 3, RunKind.REGULAR)


@pytest.mark.parametrize("field", ["tfr_settled_by", "notice_paid_by"])
def test_a_field_that_is_not_a_run_is_refused(field: str) -> None:
    """A date string is not the run that paid."""
    with pytest.raises(InvalidInputError, match=f"TerminationState.{field}"):
        TerminationState(**{field: "2026-03"})  # type: ignore[arg-type]


def test_a_run_keeps_what_it_did_not_pay() -> None:
    """Settling the TFR leaves the notice of an earlier run."""
    earlier = PayrollRunId(2026, 2, RunKind.REGULAR)
    state = TerminationState(notice_paid_by=earlier)

    after = state.after(_MARCH, settles_tfr=True, pays_notice=False)

    assert after == TerminationState(tfr_settled_by=_MARCH, notice_paid_by=earlier)
