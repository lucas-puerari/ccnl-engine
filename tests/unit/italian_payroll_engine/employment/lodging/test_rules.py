"""The dated lodging fringe and non-blocking notices for Portieri A2."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.lodging.rules import (
    lodging_fringe,
    lodging_issues,
)
from italian_payroll_engine.events import FringeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.integration.italian_payroll_engine.employment.lodging import (
    test_lodging_rules,
)
from tests.unit.italian_payroll_engine.period.context.request.test_services import (
    _context,
)


def test_lodging_fringe_is_dated_on_the_first_of_the_month() -> None:
    """The recurring benefit is dated on 1 March, not the payment date."""
    ctx = _context(test_lodging_rules._CCNL, "A2")
    request = replace(ctx.request, service_lodging=test_lodging_rules._STATED)

    (event,) = lodging_fringe(request, ctx.regular_chain, "regular").events

    assert isinstance(event, FringeEvent)
    assert event.event_date == date(2026, 3, 1)


def test_lodging_fringe_counts_only_days_employed_in_the_lodging() -> None:
    """Housed from 19 to 27 March: EUR 45 x 9 / 31 = EUR 13.06."""
    lodging = replace(test_lodging_rules._STATED, lodging_from=date(2026, 3, 19))
    ctx = _context(
        test_lodging_rules._CCNL,
        "A2",
        employment_period=EmploymentPeriod(
            date(2026, 3, 11), ended_on=date(2026, 3, 27)
        ),
        service_lodging=replace(lodging, cadastral_income=None),
    )
    request = replace(ctx.request, service_lodging=lodging)

    (event,) = lodging_fringe(request, ctx.regular_chain, "regular").events

    assert isinstance(event, FringeEvent)
    assert event.amount == Decimal("13.06")


def test_missing_lodging_valuation_does_not_add_a_fringe_event() -> None:
    """A service lodging without its rendita and expenses adds no fringe event."""
    ctx = _context(test_lodging_rules._CCNL, "A2")
    request = replace(
        ctx.request, service_lodging=ServiceLodging(heating=LodgingHeating.CENTRAL)
    )

    found = lodging_fringe(request, ctx.regular_chain, "regular")

    assert found is request
    assert not any(isinstance(event, FringeEvent) for event in found.events)


def test_stated_central_lodging_needs_no_notices() -> None:
    """A complete lodging has no fringe or amount notice to include."""
    ctx = _context(
        test_lodging_rules._CCNL, "A2", service_lodging=test_lodging_rules._STATED
    )

    assert lodging_issues(ctx) == ()


def test_unstated_lodging_returns_an_explicitly_non_blocking_notice() -> None:
    """An unknown fringe value leaves the payroll payable on its account."""
    ctx = _context(test_lodging_rules._CCNL, "A2")

    (notice,) = lodging_issues(ctx)

    assert notice.blocks is False
    assert notice.capability == "fringe_benefit"
    assert (
        "its rendita or expenses are not stated, so the tax and INPS bases leave it out"
        in notice.message
    )


@pytest.mark.parametrize(
    ("level", "run", "lodging"),
    [
        ("A1", PayrollRun.regular(year=2026, month=3), None),
        ("A2", PayrollRun.thirteenth(year=2026, payment_month=12), None),
        (
            "A2",
            PayrollRun.regular(year=2026, month=3),
            ServiceLodging(
                heating=LodgingHeating.CENTRAL,
                non_resident_rooms=2,
                heating_months=frozenset({3}),
                energy_substitute=Decimal(10),
            ),
        ),
    ],
    ids=["level-without-lodging", "extra-month", "non-resident-substitute"],
)
def test_lodging_needs_no_fringe_valuation_without_regular_housing(
    level: str, run: PayrollRun, lodging: ServiceLodging | None
) -> None:
    """No lodging valuation is required when the run does not grant housing in kind."""
    ctx = _context(
        test_lodging_rules._CCNL, level, run.month, run=run, service_lodging=lodging
    )

    assert lodging_issues(ctx) == ()


@pytest.mark.parametrize(
    ("lodging", "explanation"),
    [
        (
            replace(test_lodging_rules._STATED, heating=LodgingHeating.SUBSTITUTE),
            (
                "the heating substitute of EUR 33.96 (art. 119 c. 2) is paid in the "
                "months of the heating period, which are not stated (heating_months)"
            ),
        ),
        (
            replace(
                test_lodging_rules._STATED,
                non_resident_rooms=2,
                heating_months=frozenset({3}),
            ),
            (
                "the value of 40 kWh of a non-resident substitute (art. 27 c. 5) is "
                "not stated (energy_substitute)"
            ),
        ),
    ],
    ids=["heating-months", "energy-value"],
)
def test_substitute_notice_explains_which_input_is_missing(
    lodging: ServiceLodging, explanation: str
) -> None:
    """The notice identifies the omitted substitute input and its public fact."""
    ctx = _context(test_lodging_rules._CCNL, "A2", service_lodging=lodging)

    (notice,) = lodging_issues(ctx)

    assert notice.message == f"{explanation}: state Employment.service_lodging"
    assert notice.capability == "base_salary"
