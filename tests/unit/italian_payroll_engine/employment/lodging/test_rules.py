"""The dated lodging fringe and non-blocking notices for Portieri A2."""

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.employment.lodging.rules import (
    lodging_fringe,
    lodging_issues,
)
from italian_payroll_engine.events import FringeEvent
from italian_payroll_engine.inputs import LodgingHeating, ServiceLodging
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


def test_missing_lodging_valuation_does_not_add_a_fringe_event() -> None:
    """The house in kind is not a guessed fringe benefit without its rendita and expenses."""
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
