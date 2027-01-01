"""Tests for the rules of a CCNL that changed between two dates.

The test CCNL moves the level 2 salary from 600 to 650 on 1 March 2025, starts
the fund ``NEW`` on the same day and the fund ``LATER`` on 1 January 2027;
every other rule keeps its value.
"""

from __future__ import annotations

from datetime import UTC, date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.comparison.ruleset.services import RuleChange, diff_ccnl
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.builders import TEST_PROV, make_ccnl_dict

_BEFORE = date(2024, 6, 1)
_AFTER = date(2025, 6, 1)
_STEP = date(2025, 3, 1)


def _period(
    value: str, valid_from: str, valid_until: str | None = None
) -> dict[str, Any]:
    return {
        "valid_from": valid_from,
        "valid_until": valid_until,
        "value": value,
        "provenance": TEST_PROV,
    }


def _ccnl() -> CCNL:
    data = make_ccnl_dict()
    data["levels"][0]["base_salary"] = {
        "periods": [
            _period("600.00", "2020-01-01", "2025-03-01"),
            _period("650.00", "2025-03-01"),
        ]
    }
    data["parameters"]["employer_funds"] = [
        {
            "code": "LATER",
            "description": "Fund not started on either date",
            "rate": {"periods": [_period("0.01", "2027-01-01")]},
        },
        {
            "code": "NEW",
            "description": "New fund",
            "rate": {"periods": [_period("0.02", "2025-03-01")]},
        },
    ]
    return CCNL.model_validate(data)


def test_only_the_rules_with_another_value_are_reported() -> None:
    """A raise and a new fund, each from its own day and with its source."""
    ccnl = _ccnl()
    salary = ccnl.levels[0].base_salary.periods[1]
    _, new = ccnl.parameters.employer_funds

    diff = diff_ccnl(ccnl, _BEFORE, _AFTER)

    assert diff.changes == (
        RuleChange(
            path="levels[2].base_salary",
            label="Level 2 - base salary",
            unit="EUR/month",
            from_value=Decimal("600.00"),
            to_value=Decimal("650.00"),
            effective_date=_STEP,
            provenance=salary.provenance,
        ),
        RuleChange(
            path="parameters.employer_funds[NEW].rate",
            label="Employer fund NEW - rate",
            unit="%",
            from_value=None,
            to_value=Decimal("0.02"),
            effective_date=_STEP,
            provenance=new.rate.periods[0].provenance,
        ),
    )
    assert (diff.ccnl_id, diff.from_date, diff.to_date) == ("test", _BEFORE, _AFTER)
    assert (diff.affected_rules, diff.affected_scenarios) == (2, 0)
    assert diff.regression_status == "not_run"
    assert diff.readiness == ccnl.verification.readiness
    assert diff.generated_at.tzinfo is UTC


@pytest.mark.parametrize("to_date", [_BEFORE, date(2024, 5, 31)])
def test_the_second_date_must_follow_the_first(to_date: date) -> None:
    """The same day compares nothing, an earlier one runs backwards."""
    with pytest.raises(InvalidInputError, match="must be strictly after") as raised:
        diff_ccnl(_ccnl(), _BEFORE, to_date)

    assert raised.value.remediation == (
        "Swap the arguments or use a to_date that is later than from_date."
    )
