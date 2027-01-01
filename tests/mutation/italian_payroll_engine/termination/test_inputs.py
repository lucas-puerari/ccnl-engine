"""What a stated TFR payout must come with."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

from italian_payroll_engine.termination.inputs import TerminationTFREvent
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_DAY = date(2026, 3, 31)


def test_a_payout_without_its_rate_says_what_to_state() -> None:
    """The engine computes the rate only on the TFR it computes."""
    assert_refused(
        partial(TerminationTFREvent, _DAY, amount=Decimal(1000)),
        "TerminationTFREvent.amount needs its separate_tax_rate: the engine "
        "computes the rate only on the TFR it computes (omit amount), since "
        "art. 19 c. 1 TUIR takes the revaluations already taxed out of the "
        "taxable",
        "TerminationTFREvent.separate_tax_rate",
        "termination_tfr",
    )
