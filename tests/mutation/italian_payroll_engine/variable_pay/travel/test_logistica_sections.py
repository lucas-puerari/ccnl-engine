"""Hand oracle: the Logistica trasferta of the non-travelling staff, by section.

Testo unico of 25 September 2025.  Sezione prima, art. 62: a worker on a
mission is refunded its costs (c. 1); only the staff "affiancato" to the
travelling staff on an extra-urban service has the allowance (c. 3), in
Italy 23.80 for more than 6 up to 12 hours, 35.02 from 12 to 18, 43.16 from
18 (abroad 31.94, 45.05, 62.49); none up to 6 hours (c. 8).

Sezione seconda, art. 79: an employer of the legacy section pays every
worker on a mission 50% of the daily retribuzione di fatto (monthly over 26,
art. 73 c. 5) for more than 12 hours away, without the EDR of 2021.  Level
4, March 2026, hired 2020 (no EDR of 2011): 1,850.23 / 26 x 50% =
35.5813... = 35.58 a day; 12 hours pay nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)
_SIDE = "affiancato_viaggiante"


def _decision_inputs(
    roles: frozenset[str] | None,
    hours: str,
    *,
    legacy: bool | None = False,
    abroad: bool = False,
    tfr_base: str | None = None,
) -> dict[str, object]:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        abroad=abroad,
        tfr_base=tfr_base,  # type: ignore[arg-type]
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(
            headcount=Headcount(50), legacy_section_applicable=legacy
        ),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="logistica-trasporto-confetra",
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        category=WorkerCategory.IMPIEGATO,
        roles=roles,
        employment_period=EmploymentPeriod(started_on=date(2020, 1, 1)),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return dict(decision.inputs)


@pytest.mark.parametrize(
    ("roles", "hours", "abroad", "daily"),
    [
        (frozenset({_SIDE}), "13", False, "35.02"),
        (frozenset({_SIDE}), "6.5", False, "23.80"),
        (frozenset({_SIDE}), "20", True, "62.49"),
        (frozenset({_SIDE}), "6", False, "0"),
        (frozenset(), "13", False, "0"),
    ],
    ids=["beside-13h", "beside-just-over-6h", "beside-abroad", "six-hours", "clerk"],
)
def test_the_first_section_pays_the_staff_beside_the_drivers(
    roles: frozenset[str], hours: str, abroad: bool, daily: str
) -> None:
    """Art. 62 c. 3 bands to the affiancato only; a clerk is refunded only."""
    inputs = _decision_inputs(roles, hours, abroad=abroad)
    assert inputs["daily_amount"] == Decimal(daily)
    assert inputs["tfr_base"] == "above_exempt"


def test_the_first_section_needs_the_roles() -> None:
    """Without Employment.roles the run cannot tell the affiancato apart."""
    with pytest.raises(MissingRuleError, match="some roles only"):
        _decision_inputs(None, "13")


@pytest.mark.parametrize(
    ("hours", "daily"),
    [("13", "35.58"), ("24", "35.58"), ("12", "0")],
    ids=["over-12h", "whole-day", "twelve-hours"],
)
def test_the_legacy_section_pays_half_the_daily_pay(hours: str, daily: str) -> None:
    """Art. 79: 1,850.23 / 26 x 50% = 35.58, to every worker, past 12 hours."""
    inputs = _decision_inputs(frozenset(), hours, legacy=True, tfr_base="whole")
    assert inputs["daily_amount"] == Decimal(daily)


def test_the_legacy_section_states_no_tfr_rule() -> None:
    """Art. 79 is silent on the TFR: the event must state it."""
    with pytest.raises(MissingRuleError, match="TFR"):
        _decision_inputs(frozenset(), "13", legacy=True)


def test_an_unknown_section_is_rejected() -> None:
    """The two sections pay apart: the run needs the employer's."""
    with pytest.raises(MissingRuleError, match="legacy_section_applicable"):
        _decision_inputs(frozenset({_SIDE}), "13", legacy=None)
