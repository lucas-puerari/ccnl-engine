"""Art. 102: EUR 1,800 salary + EUR 200 increments = EUR 2,000.

At the 25-year movement milestone, 0.9066 x 2,000 = EUR 1,813.20;
24 years or an ineligible professional-area level pays EUR 0. The monthly
chain is only an approximation of the enumerated Art. 102 pay components.
"""

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


def test_bundled_bcc_qd3_movement_award() -> None:
    """EUR 4,396.88 + 7 x EUR 109.61 (95.31 + 14.30 ex ristrutturazione) = 5,164.15.

    The QD3 award is 0.9066 x 5,164.15 = EUR 4,681.82 in April;
    an area worker, or a QD3 with only 24 years, receives EUR 0.
    This excludes unprovided individual allowances.
    """

    def run(level: str, service_from: date) -> list[Decimal]:
        result = calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, 4),
                payment_date=date(2026, 4, 27),
                ccnl_id="bcc-credito-cooperativo",
                level_code=level,
                opening_state=PeriodState.zero(),
                roles=frozenset(),
                events=(),
                employment_period=EmploymentPeriod(started_on=date(2010, 7, 15)),
                seniority=SeniorityFact.since(service_from, SenioritySource.PAYSLIP),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        return [
            item.amount for item in result.pay_items if item.kind == "bonus_earning"
        ]

    assert run("QD3", date(2001, 4, 15)) == [Decimal("4681.82")]
    assert run("3AP3", date(2001, 4, 15)) == []
    assert run("QD3", date(2002, 4, 15)) == []


def _bundled_run(
    seniority: SeniorityFact,
    elements: tuple[IndividualElement, ...] = (),
    level: str = "QD3",
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 4),
            payment_date=date(2026, 4, 27),
            ccnl_id="bcc-credito-cooperativo",
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            employment_period=EmploymentPeriod(started_on=date(2010, 7, 15)),
            seniority=seniority,
            individual_elements=elements,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _bundled_award(
    seniority: SeniorityFact, elements: tuple[IndividualElement, ...] = ()
) -> list[Decimal]:
    result = _bundled_run(seniority, elements)
    return [item.amount for item in result.pay_items if item.kind == "bonus_earning"]


def _notices(seniority: SeniorityFact, level: str = "QD3") -> list[bool]:
    result = _bundled_run(seniority, level=level)
    return [i.blocks for i in result.issues if i.code == "loyalty_career_unknown"]


def test_an_unstated_career_is_a_notice_where_the_award_can_be_owed() -> None:
    """A QD3 without career months gets one non-blocking notice.

    Stated career months, or a level the award never reaches, give none.
    """
    service = SeniorityFact.since(date(2020, 7, 1), SenioritySource.PAYSLIP)
    assert _notices(service) == [False]
    assert _notices(replace(service, career_months=0)) == []
    assert _notices(service, level="3AP3") == []


def test_bundled_bcc_award_takes_only_the_enumerated_elements() -> None:
    """0.9066 x (5,164.15 + 220.00 preposto) = EUR 4,881.27.

    The superminimo of EUR 500 is not among the items of art. 102.
    """
    elements = (
        IndividualElement(code="indennita_preposto_succursale", monthly=Decimal(220)),
        IndividualElement(code="superminimo", monthly=Decimal(500)),
    )
    service = SeniorityFact.since(date(2001, 4, 15), SenioritySource.PAYSLIP)
    assert _bundled_award(service, elements) == [Decimal("4881.27")]


def test_bundled_bcc_award_counts_the_movement_career() -> None:
    """QD3 since July 2020 (68 months on 15 March 2026), 299 movement months.

    The 300th month of the movement falls on 15 April 2026; one scatto
    since the nomina: 0.9066 x (4,396.88 + 109.61) = EUR 4,085.58. Without
    the career the 69 months of the scatti pay nothing.
    """
    since_nomina = SeniorityFact(
        months=68,
        as_of=date(2026, 3, 15),
        source=SenioritySource.EMPLOYER_RECORDS,
        career_months=299,
    )
    assert _bundled_award(since_nomina) == [Decimal("4085.58")]
    assert _bundled_award(replace(since_nomina, career_months=None)) == []
