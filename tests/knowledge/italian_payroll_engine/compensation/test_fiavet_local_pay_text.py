"""Fiavet signed 2019 arts. 16, 117 and 149, pp. 12, 48 and 58."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.events import MonthlyRateiEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def test_existing_provincial_supplement_is_added_to_national_pay() -> None:
    """The attested EUR 35 provincial supplement raises March EUR 1640.69 to 1675.69."""
    supplement = SecondLevelElement(
        "provincial_supplement",
        Decimal(35),
        SecondLevelAgreement.TERRITORIAL,
        date(1974, 7, 1),
        levels=("4",),
    )
    bare = run("regular", 3, ccnl=_AGREEMENT)
    local = run(
        "regular", 3, ccnl=_AGREEMENT, employer={"second_level_elements": (supplement,)}
    )
    assert bare.period_gross == Decimal("1640.69")
    assert local.period_gross == Decimal("1675.69")


def test_local_agreement_pays_the_two_deferred_twelfths_in_march() -> None:
    """Monthly ratei add EUR 136.72 each, not a payment of the TFR balance."""
    bare = run("regular", 3, ccnl=_AGREEMENT)
    monthly = run(
        "regular", 3, ccnl=_AGREEMENT, events=(MonthlyRateiEvent(date(2026, 3, 31)),)
    )
    assert monthly.period_gross - bare.period_gross == Decimal("273.44")
    assert not any(i.kind == "tfr_settlement_item" for i in monthly.pay_items)


@pytest.mark.parametrize(("banked", "expected"), [(True, "0"), (False, "124.01")])
def test_seasonal_overtime_is_rested_unless_the_worker_opts_out(
    banked: bool, expected: str
) -> None:
    """Ten July hours pay no cash, or EUR 1640.69 / 172 x 1.30 x 10."""
    contract = FixedTerm(
        naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 9, 30)
    )
    result = run(
        "regular",
        7,
        ccnl=_AGREEMENT,
        hired=date(2026, 6, 1),
        events=(OvertimeEvent(date(2026, 7, 10), Decimal(10), banked=banked),),
        employment={"contract_type": contract},
        employer={"options": {"seasonal_business": "seasonal"}},
    )
    earnings = sum(
        (i.amount for i in result.pay_items if i.kind == "overtime_earning"), Decimal(0)
    )
    assert earnings == Decimal(expected)


def test_seasonal_contract_extension_earns_partial_month_ratei() -> None:
    """October two working days earn EUR 1680.69 x 2/26 and 2/26 of each twelfth."""
    hired, last = date(2026, 6, 1), date(2026, 10, 2)
    contract = FixedTerm(
        naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 9, 30)
    )
    result = run(
        "regular",
        10,
        ccnl=_AGREEMENT,
        hired=hired,
        period=EmploymentPeriod(hired, last, TerminationCause.MUTUAL_AGREEMENT),
        employment={"contract_type": contract},
        employer={"options": {"seasonal_business": "seasonal"}},
    )
    assert amount(result, "base_salary_2026-10-regular") == Decimal("129.28")
    assert sorted(
        i.amount for i in result.pay_items if i.kind == "extra_month_earning"
    ) == [Decimal("430.95"), Decimal("571.00")]
