"""An award, ordinary pricing and a grade move settle in that order."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.rules import (
    individual_element_decisions,
    price_individual_elements,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("sanita-privata-aiop-aris")
_DAY = date(2026, 4, 1)
_MARCH = date(2026, 3, 1)
_AWARD = IndividualElement("coordination_variable", Decimal("129.11"))
_ROLES = frozenset({"healthcare_coordinator"})


def test_award_uses_request_roles_before_building_the_allowance() -> None:
    """The active award pays 129.11 in regular months, outside TFR."""
    request = PeriodCalculationRequest(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code="D",
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=4),
        payment_date=_DAY,
        roles=_ROLES,
        individual_elements=(_AWARD,),
    )
    with pytest.raises(InvalidInputError, match="requires a qualifying appointment"):
        price_individual_elements(_CCNL, "D", (_AWARD,), _DAY)
    settled, decisions = price_individual_elements(
        _CCNL, "D", (_AWARD,), _DAY, request=request
    )
    line = settled.level_by_code("D").fixed_allowances[-1]
    assert (line.code, line.monthly.value_at(_DAY), line.months_per_year) == (
        _AWARD.code,
        Decimal("129.11"),
        12,
    )
    assert not line.tfr_relevant
    assert decisions is not None
    (decision,) = decisions
    assert decision.amount == Decimal("129.11")
    assert (
        decision.source
        == _CCNL.parameters.individual_awards[_AWARD.code].provenance.location
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(contract=SimpleNamespace(individual_decisions=decisions)),
    )
    assert individual_element_decisions(ctx) == decisions


@pytest.mark.parametrize(
    ("personal", "duties", "personal_paid", "duties_paid"),
    [("100", "20", "40.93", "0.00"), ("5", "100", "0.00", "25.93")],
)
def test_a_recorded_move_does_not_spend_the_same_renewal_twice(
    personal: str, duties: str, personal_paid: str, duties_paid: str
) -> None:
    """The 79.07 move includes the D1 rise; ordinary spends 10 or only 5."""
    level = _CCNL.level_by_code("D1")
    raised = level.model_copy(
        update={
            "base_salary": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2026, 2, 1),
                        valid_until=_MARCH,
                        gap_kind=SalaryGapKind.UNKNOWN,
                    ),
                    ValidityPeriod(
                        valid_from=_MARCH, valid_until=_DAY, value=Decimal("2022.94")
                    ),
                    ValidityPeriod(
                        valid_from=_DAY, valid_until=None, value=Decimal("2032.94")
                    ),
                )
            ),
        }
    )
    ccnl = _CCNL.model_copy(
        update={
            "levels": tuple(
                raised if grade.code == "D1" else grade for grade in _CCNL.levels
            ),
        }
    )
    elements = (
        IndividualElement(
            "superminimo", Decimal(personal), absorbable=True, as_of=_MARCH
        ),
        IndividualElement(
            "higher_duties_monthly", Decimal(duties), as_of=_MARCH, extra_months=False
        ),
        IndividualElement("frozen_ria", Decimal(50)),
    )
    fact = SeniorityFact(
        240,
        _MARCH,
        SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(_DAY, "D"),
    )
    settled, decisions = price_individual_elements(ccnl, "D1", elements, _DAY, fact)
    assert decisions is not None
    assert [decision.amount for decision in decisions] == [
        Decimal(personal_paid),
        Decimal(duties_paid),
        Decimal(50),
    ]
    policy = ccnl.parameters.promotion_absorption
    assert policy is not None
    assert [decision.source for decision in decisions] == [
        policy.provenance.location,
        policy.provenance.location,
        None,
    ]
    lines = settled.level_by_code("D1").fixed_allowances[-3:]
    assert [(line.code, line.monthly.value_at(_DAY)) for line in lines] == [
        ("superminimo", Decimal(personal_paid)),
        ("higher_duties_monthly", Decimal(duties_paid)),
        ("frozen_ria", Decimal(50)),
    ]
    assert Decimal(personal) + Decimal(duties) - sum(
        (line.monthly.value_at(_DAY) for line in lines[:2]), Decimal(0)
    ) == Decimal("79.07")


def test_a_relative_clause_keeps_its_source_alongside_awards() -> None:
    """An ABI guarantee has no reduction on its opening day."""
    bank = load_ccnl("bancari-abi")
    policy = bank.parameters.relative_individual_absorption
    assert policy is not None
    ccnl = bank.model_copy(
        update={
            "parameters": bank.parameters.model_copy(
                update={
                    "individual_awards": _CCNL.parameters.individual_awards,
                }
            )
        }
    )
    element = IndividualElement(policy.code, Decimal(42), absorbable=True, as_of=_DAY)
    _, decisions = price_individual_elements(ccnl, policy.level, (element,), _DAY)
    assert decisions is not None
    (decision,) = decisions
    assert (decision.amount, decision.source) == (
        Decimal(42),
        policy.provenance.location,
    )
