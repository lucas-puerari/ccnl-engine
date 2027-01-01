"""What a stated TFR payout must come with."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import Any

import pytest

from italian_payroll_engine.termination.inputs import TerminationTFREvent
from tests.unit.italian_payroll_engine.refusals import assert_refused

_DAY = date(2026, 3, 31)


@pytest.mark.parametrize(
    ("kwargs", "field", "expected", "value"),
    [
        ({"event_date": "bad"}, "event_date", "a date (not a datetime)", "'bad'"),
        ({"amount": Decimal(-1)}, "amount", "a finite Decimal >= 0", "Decimal('-1')"),
        (
            {"separate_tax_rate": Decimal("1.01")},
            "separate_tax_rate",
            "a finite Decimal >= 0 and <= 1",
            "Decimal('1.01')",
        ),
        (
            {"official_rate": Decimal("1.01")},
            "official_rate",
            "a finite Decimal >= 0 and <= 1",
            "Decimal('1.01')",
        ),
        ({"eligible_death_survivor": 1}, "eligible_death_survivor", "a bool", "1"),
    ],
)
def test_invalid_event_values_are_refused(
    kwargs: dict[str, Any], field: str, expected: str, value: str
) -> None:
    """Invalid values identify the field, its bounds and the feature."""
    arguments: dict[str, Any] = {"event_date": _DAY} | kwargs
    path = f"TerminationTFREvent.{field}"
    assert_refused(
        partial(TerminationTFREvent, **arguments),
        f"{path} must be {expected}; got {value}",
        path,
        "termination_tfr",
    )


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
