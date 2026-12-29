"""Chimica: the elemento perequativo of an employer without a premio.

Renewal of 15/10/2015, p. 9: the firms "nelle quali non è contrattato il
premio di partecipazione" apply the premio variabile PMI or, "in qualità di
elemento perequativo", the table of p. 22: from 1/1/2018 D 31, A 41.
An employer that does not state whether it has a premio pays it, with a
notice that does not block the run (general criterion 4).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _run(level: str, premium: bool | None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=premium
            ),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _gross(level: str, *, premium: bool | None) -> Decimal:
    return _run(level, premium).period_gross


def _premium_issues(result: PeriodResult) -> list[tuple[str, bool, str]]:
    return [
        (i.status.value, i.blocks, i.message)
        for i in result.issues
        if i.code == "second_level_premium_unknown"
    ]


@pytest.mark.parametrize(("level", "amount"), [("D1", "31"), ("A1", "41"), ("F", "21")])
def test_an_employer_without_a_premio_pays_it(level: str, amount: str) -> None:
    """The category amount on top of the pay of an employer with a premio."""
    without = _gross(level, premium=False)
    assert without - _gross(level, premium=True) == Decimal(amount)


def test_an_unstated_premio_pays_it_with_a_notice() -> None:
    """D1, March 2026: the 31.00 is paid and a provisional notice names it."""
    result = _run("D1", None)

    assert result.period_gross - _gross("D1", premium=True) == Decimal(31)
    ((status, blocks, message),) = _premium_issues(result)
    assert (status, blocks) == ("provisional", False)
    assert message.startswith("the level pays ELEMENTO_PEREQUATIVO only")
    assert "the amounts shown pay it" in message


@pytest.mark.parametrize("premium", [True, False])
def test_a_stated_premio_gives_no_notice(premium: bool) -> None:
    """Stated either way, the run names no missing premium."""
    assert _premium_issues(_run("D1", premium)) == []


def test_paid_when_unstated_needs_what_replaces_it() -> None:
    """The flag reads the employer fact of ``replaced_by``: without it, refused."""
    monthly = {
        "periods": [{"valid_from": "2018-01-01", "valid_until": None, "value": "21"}]
    }
    base = {"code": "X", "description": "x", "monthly": monthly}
    with pytest.raises(ValidationError, match="paid_when_unstated needs replaced_by"):
        Allowance.model_validate(base | {"paid_when_unstated": True})
    kept = Allowance.model_validate(
        base | {"paid_when_unstated": True, "replaced_by": "second_level_premium"}
    )
    assert kept.paid_when_unstated
