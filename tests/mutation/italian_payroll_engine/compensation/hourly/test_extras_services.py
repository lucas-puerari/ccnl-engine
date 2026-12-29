"""Turismo art. 155: four hours paid for each service and the territorial rate.

Art. 155 c. 3 of the CCNL of 20 February 2010: 'il compenso orario
omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore';
each separate service is paid at least four hours (maintainer decision of
2026-12-07, worker-favourable reading).  Level 5 from May 2026: 14.85.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import ContributableHours, FixedTerm, NoPensionFund
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.legal_scenario

_CCNLS = ("turismo-federalberghi", "turismo-federalberghi-alberghi-minori")


def _extra(
    ccnl_id: str, hours: ContributableHours, elements: Decimal | None = None
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="5",
                contract_type=FixedTerm(),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
                roles=frozenset({"extra"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                ordinary_hours_worked=hours,
                hourly_pay_elements=elements,
            ),
        )
    )


def _base(result: PeriodResult) -> Decimal:
    items = result.pay_items
    return sum((i.amount for i in items if i.kind == "base_salary_earning"), Decimal(0))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_a_short_service_is_paid_four_hours(ccnl_id: str) -> None:
    """Services of 2 and 5 hours: (4 + 5) x 14.85 = 133.65, not 7 x 14.85."""
    hours = ContributableHours(Decimal(7), services=(Decimal(2), Decimal(5)))
    result = _extra(ccnl_id, hours, Decimal(0))
    assert _base(result) == Decimal("133.65")
    assert not [i for i in result.issues if i.code == "hourly_rate_elements_unknown"]


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_hours_without_services_are_not_computed(ccnl_id: str) -> None:
    """Seven hours without their services: the pay of the month is unknown."""
    result = _extra(ccnl_id, ContributableHours(Decimal(7)), Decimal(0))
    assert _base(result) == 0
    assert "hourly_pay_hours_unknown" in [i.code for i in result.issues if i.blocks]


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_a_month_without_hours_needs_no_services(ccnl_id: str) -> None:
    """No hour worked: nothing is paid and nothing is missing."""
    result = _extra(ccnl_id, ContributableHours(Decimal(0)), Decimal(0))
    assert _base(result) == 0
    assert not [i for i in result.issues if i.code == "hourly_pay_hours_unknown"]


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_territorial_elements_add_to_the_national_rate(ccnl_id: str) -> None:
    """A territorial 1.15 an hour: 5 x (14.85 + 1.15) = 80.00."""
    hours = ContributableHours(Decimal(5), services=(Decimal(5),))
    assert _base(_extra(ccnl_id, hours, Decimal("1.15"))) == Decimal("80.00")


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_unstated_elements_pay_the_national_rate_with_a_notice(ccnl_id: str) -> None:
    """Not stated: 5 x 14.85 = 74.25 and a notice that does not block."""
    hours = ContributableHours(Decimal(5), services=(Decimal(5),))
    result = _extra(ccnl_id, hours)
    assert _base(result) == Decimal("74.25")
    notices = [i for i in result.issues if i.code == "hourly_rate_elements_unknown"]
    assert len(notices) == 1
    assert not notices[0].blocks


def test_services_must_sum_to_the_hours() -> None:
    """The services are the hours of the month, split."""
    with pytest.raises(InvalidInputError, match="must sum to value 7"):
        ContributableHours(Decimal(7), services=(Decimal(2), Decimal(4)))
    with pytest.raises(InvalidInputError, match=r"services\[0\]"):
        ContributableHours(Decimal(0), services=(Decimal(0),))
    listed: list[Decimal] = [Decimal(2), Decimal(4)]
    hours = ContributableHours(Decimal(6), services=listed)  # type: ignore[arg-type]
    assert hours.services == (Decimal(2), Decimal(4))
