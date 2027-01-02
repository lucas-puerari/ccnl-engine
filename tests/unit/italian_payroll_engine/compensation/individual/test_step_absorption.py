"""Individual pay agrees with the decision after seniority-step absorption."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual import rules
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.individual.rules import (
    _absorbed,
    _amount_on,
    _offset_allowance,
    individual_element_decisions,
    monthly_on,
    with_individual_elements,
)
from italian_payroll_engine.compensation.individual.step.rules import step_increase
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityPromotion,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_GRANTED = date(2026, 6, 1)
_DAY = date(2026, 12, 1)
_ELEMENTS = (
    IndividualElement("merit", Decimal(100), absorbable=True, as_of=_GRANTED),
    IndividualElement("protected", Decimal(80), as_of=_GRANTED),
)
_FACT = SeniorityFact.since(date(2023, 10, 1), SenioritySource.EMPLOYER_RECORDS)


@pytest.mark.parametrize(("protected", "expected"), [(True, "79.34"), (False, "44.34")])
def test_individual_element_decisions_pass_the_step_inputs(
    protected: bool,
    expected: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """One 20.66 step, plus 35 of minimum unless the November rise is protected."""
    ccnl = load_ccnl("commercio-confcommercio")
    params = ccnl.parameters.model_copy(
        update={
            "absorb_seniority_steps": True,
            "minimum_not_absorbed_from": date(2026, 11, 1) if protected else None,
        }
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    level = ccnl.level_by_code("4")
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(individual_elements=_ELEMENTS, seniority=_FACT),
            worker_category=None,
            contract=SimpleNamespace(
                ccnl=ccnl, level=level, tctx=SimpleNamespace(pay=_DAY)
            ),
        ),
    )
    step = Mock(wraps=step_increase)
    monkeypatch.setattr(rules, "step_increase", step)
    decision, ordinary = individual_element_decisions(ctx)
    step.assert_called_once_with(ccnl, "4", _FACT, _GRANTED, _DAY)
    assert (
        decision.status,
        decision.reason_code,
        decision.amount,
        decision.inputs,
    ) == (
        CalculationStatus.FINAL,
        "individual_element_absorbed",
        Decimal(expected),
        {"element": "merit", "stated": Decimal(100), "as_of": "2026-06-01"},
    )
    assert (ordinary.reason_code, ordinary.amount) == (
        "individual_element_paid",
        Decimal(80),
    )


def test_with_individual_elements_passes_only_absorbable_elements_to_steps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The November minimum stays; the step reduces 100 to 79.34 at every level."""
    ccnl = load_ccnl("commercio-confcommercio")
    params = ccnl.parameters.model_copy(
        update={
            "absorb_seniority_steps": True,
            "minimum_not_absorbed_from": date(2026, 11, 1),
        }
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    step = Mock(wraps=step_increase)
    monkeypatch.setattr(rules, "step_increase", step)
    changed = with_individual_elements(ccnl, "4", _ELEMENTS, _DAY, _FACT)
    step.assert_called_once_with(ccnl, "4", _FACT, _GRANTED, _DAY)
    for code in ("4", "5"):
        lines = changed.level_by_code(code).fixed_allowances[-2:]
        assert [(a.code, a.monthly.value_at(_DAY)) for a in lines] == [
            ("merit", Decimal("79.34")),
            ("protected", Decimal(80)),
        ]


def test_step_delta_uses_the_adjusted_counts_and_the_ordinary_rate() -> None:
    """The adjustment matures the first step at grant; a second adds 20.66."""
    ccnl = load_ccnl("commercio-confcommercio")
    ruleset = ccnl.parameters.seniority_increments
    increments = ruleset.model_copy(
        update={
            "maximum_count": 0,
            "maximum_count_by_level": {"4": 10},
            "first_cadence_months": 24,
            "cadence_months": 24,
            "apprentice_level_amount": False,
            "apprentice_amount": None,
        }
    )
    params = ccnl.parameters.model_copy(
        update={"absorb_seniority_steps": True, "seniority_increments": increments}
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    fact = SeniorityFact(
        23, _GRANTED, SenioritySource.PAYSLIP, step_months_adjustment=1
    )
    assert step_increase(ccnl, "4", fact, _GRANTED, date(2026, 8, 1)) == 0
    assert step_increase(ccnl, "4", fact, _GRANTED, date(2028, 6, 1)) == Decimal(
        "20.66"
    )


def test_a_zero_month_count_does_not_mature_a_one_month_step() -> None:
    """Zero at grant and one month at payment add a single 20.66 step."""
    ccnl = load_ccnl("commercio-confcommercio")
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={"first_cadence_months": 1}
    )
    params = ccnl.parameters.model_copy(
        update={"absorb_seniority_steps": True, "seniority_increments": increments}
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    fact = SeniorityFact.since(_GRANTED, SenioritySource.EMPLOYER_RECORDS)
    assert step_increase(ccnl, "4", fact, _GRANTED, date(2026, 7, 1)) == Decimal(
        "20.66"
    )


def test_no_new_step_needs_neither_a_supported_date_nor_a_level_rate() -> None:
    """No increase at grant, and no price lookup when the counts match."""
    ccnl = load_ccnl("commercio-confcommercio")
    future = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(21)
            ),
        )
    )
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={"amount_by_level": {"4": future}}
    )
    params = ccnl.parameters.model_copy(
        update={"absorb_seniority_steps": True, "seniority_increments": increments}
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    matured = SeniorityFact(60, _GRANTED, SenioritySource.PAYSLIP)
    assert step_increase(ccnl, "4", matured, _GRANTED, _GRANTED.replace(day=2)) == 0
    later = SeniorityFact.since(date(2027, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    assert step_increase(ccnl, "4", later, _GRANTED, _GRANTED) == 0


def test_monthly_on_subtracts_steps_and_floors_at_zero() -> None:
    """The 35 minimum increase gives 65 before steps; a 70 step exhausts it."""
    level = load_ccnl("commercio-confcommercio").level_by_code("4")
    assert monthly_on(_ELEMENTS[0], level, _DAY, steps=Decimal(20)) == Decimal(45)
    assert monthly_on(_ELEMENTS[0], level, _DAY, steps=Decimal(70)) == Decimal(0)


_ALLOWANCE = Allowance(
    code="supplement",
    description="Test supplement",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_GRANTED, valid_until=None, value=Decimal(50)),
        ),
    ),
)


@pytest.mark.parametrize("has_element", [False, True])
def test_absorbed_splits_regular_and_extra_pay(has_element: bool) -> None:
    """A 20 twelve-month line cuts 50 to 30 while restoring 20 for extra months."""
    element = IndividualElement("own", Decimal(20), extra_months=False)
    amounts = {"own": Decimal(20)} if has_element else {}
    result = _absorbed(_ALLOWANCE, (element,) if has_element else (), amounts, _DAY)
    if not has_element:
        assert result == (_ALLOWANCE,)
        return
    regular, extra = result
    assert (regular.monthly.value_at(_DAY), extra.monthly.value_at(_DAY)) == (
        Decimal(30),
        Decimal(20),
    )
    assert extra.months_per_year is None
    assert amounts == {"own": Decimal(0)}


def test_offset_allowance_at_zero_keeps_the_original_series() -> None:
    """Zero excess leaves the allowance itself in place, not a reconstruction."""
    assert _offset_allowance(_ALLOWANCE, Decimal(0), _DAY) is _ALLOWANCE


@pytest.mark.parametrize(
    ("monthly", "level", "code", "expected"),
    [
        ("100", "QD3", "ex_intesa_2007", "97.93"),
        ("1", "QD3", "ex_intesa_2007", "0"),
    ],
    ids=["reduced", "never-negative"],
)
def test_a_guarantee_loses_only_the_rise_beyond_the_grade_it_is_compared_to(
    monthly: str, level: str, code: str, expected: str
) -> None:
    """ABI: from March 2026 the QD3 minimum exceeds the QD2 one by 2.07 more."""
    ccnl = load_ccnl("bancari-abi")
    element = IndividualElement(
        code, Decimal(monthly), absorbable=True, as_of=date(2026, 2, 1)
    )
    amount, clause = _amount_on(
        ccnl, element, ccnl.level_by_code(level), date(2026, 3, 1), None
    )
    assert amount == Decimal(expected)
    assert clause is ccnl.parameters.relative_individual_absorption
    assert clause is not None


@pytest.mark.parametrize(
    ("level", "code"), [("QD3", "merit"), ("QD2", "ex_intesa_2007")]
)
def test_other_pay_and_other_grades_follow_the_ordinary_absorption(
    level: str, code: str
) -> None:
    """The whole rise of the minimum of the level is taken off 1,000 euro."""
    ccnl = load_ccnl("bancari-abi")
    granted, day = date(2026, 2, 1), date(2026, 3, 1)
    grade = ccnl.level_by_code(level)
    element = IndividualElement(code, Decimal(1000), absorbable=True, as_of=granted)
    rise = grade.base_salary.value_at(day) - grade.base_salary.value_at(granted)
    assert rise > 0
    assert _amount_on(ccnl, element, grade, day, None) == (Decimal(1000) - rise, None)


_FEB = date(2026, 2, 1)
_MAR = date(2026, 3, 1)


def _abi() -> CCNL:
    """Return the ABI agreement with no step for operai.

    Returns:
        The agreement; a category then shows whether it was passed on.
    """
    ccnl = load_ccnl("bancari-abi")
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={"maximum_count_by_category": {WorkerCategory.OPERAIO: 0}}
    )
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": increments})
    return ccnl.model_copy(update={"parameters": parameters})


# Nominated in 2022: the restarted clock matures 109.61 in March 2026, while
# the service alone (73 months in February) matures nothing.
_RESTARTED = SeniorityFact(
    73,
    _FEB,
    SenioritySource.PAYSLIP,
    promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
)
_QD3_REQUEST = PeriodCalculationRequest(
    employer=EmployerProfile(headcount=Headcount(20)),
    period_id=PeriodId(2026, 3),
    payment_date=date(2026, 3, 27),
    ccnl_id="bancari-abi",
    level_code="QD3",
    employment_period=EmploymentPeriod(date(2020, 1, 1)),
    seniority=_RESTARTED,
)


@pytest.mark.parametrize("absorbable", [True, False])
@pytest.mark.parametrize(
    ("monthly", "paid"), [("100", "50.46"), ("10", "0")], ids=["reduced", "floored"]
)
def test_a_steps_only_element_loses_the_new_step_and_no_renewal(
    monthly: str, paid: str, *, absorbable: bool
) -> None:
    """The 48th month pays 49.54 in March, whatever the minimum does."""
    ccnl = load_ccnl("bancari-abi")
    element = IndividualElement(
        "own", Decimal(monthly), absorbable=absorbable, as_of=_FEB, steps_only=True
    )
    fact = SeniorityFact(47, _FEB, SenioritySource.PAYSLIP)
    assert _amount_on(ccnl, element, ccnl.level_by_code("3A4"), _MAR, fact) == (
        Decimal(paid),
        None,
    )


@pytest.mark.parametrize(
    ("category", "paid"), [(None, "90.39"), (WorkerCategory.OPERAIO, "200")]
)
def test_steps_only_pay_reads_the_request_clock_and_category(
    category: WorkerCategory | None, paid: str
) -> None:
    """The nomination clock takes 109.61 off 200, except where no step is due."""
    ccnl = _abi()
    element = IndividualElement("own", Decimal(200), as_of=_FEB, steps_only=True)
    amount, _ = _amount_on(
        ccnl,
        element,
        ccnl.level_by_code("QD3"),
        _MAR,
        _RESTARTED,
        request=_QD3_REQUEST,
        category=category,
    )
    assert amount == Decimal(paid)
    changed = with_individual_elements(
        ccnl,
        "QD3",
        (element,),
        _MAR,
        _RESTARTED,
        request=_QD3_REQUEST,
        category=category,
    )
    line = changed.level_by_code("QD3").fixed_allowances[-1]
    assert line.monthly.value_at(_MAR) == Decimal(paid)


@pytest.mark.parametrize(
    ("personal", "from_month", "paid"),
    [
        ("207.61", 2, "97.93"),
        ("100", 2, "88.32"),
        ("109.60", 2, "97.92"),
        ("109.61", 2, "97.93"),
        ("55.85", 2, "44.17"),
        ("55.86", 2, "44.18"),
        ("207.61", 3, "44.17"),
    ],
)
def test_a_qd3_step_is_shared_only_up_to_its_value(
    personal: str, from_month: int, paid: str
) -> None:
    """The guarantee absorbs 2.07 plus at most the unspent part of 109.61."""
    ccnl = _abi()
    elements = (
        IndividualElement("protected", Decimal(10)),
        IndividualElement("protected_dated", Decimal(12), as_of=_FEB),
        IndividualElement("ex_intesa_2007", Decimal(100), absorbable=True, as_of=_FEB),
        IndividualElement(
            "own", Decimal(personal), as_of=date(2026, from_month, 1), steps_only=True
        ),
    )
    request = replace(_QD3_REQUEST, individual_elements=elements)
    changed = with_individual_elements(
        ccnl, "QD3", elements, _MAR, _RESTARTED, request=request
    )
    level = changed.level_by_code("QD3")
    ctx = build_context(request, bundled_repository(), bundled_policies())
    personal_left = max(
        Decimal(0), Decimal(personal) - (Decimal("109.61") if from_month == 2 else 0)
    )
    assert tuple(
        line.monthly.value_at(_MAR) for line in level.fixed_allowances[-2:]
    ) == (Decimal(paid), personal_left)
    assert tuple(decision.amount for decision in individual_element_decisions(ctx)) == (
        Decimal(10),
        Decimal(12),
        Decimal(paid),
        personal_left,
    )


@pytest.mark.parametrize(
    ("day", "category", "paid"),
    [
        (date(2029, 2, 1), None, ("197.93", "10.39")),
        (date(2029, 3, 1), None, ("144.17", "0")),
        (date(2029, 3, 1), WorkerCategory.OPERAIO, ("197.93", "120")),
    ],
)
def test_only_the_unused_part_of_each_step_can_reduce_the_guarantee(
    day: date, category: WorkerCategory | None, paid: tuple[str, str]
) -> None:
    """The second 109.61 step clears 10.39 then absorbs 53.76, not 99.22."""
    elements = (
        IndividualElement("ex_intesa_2007", Decimal(200), absorbable=True, as_of=_FEB),
        IndividualElement("own", Decimal(120), as_of=_FEB, steps_only=True),
    )
    level = with_individual_elements(
        _abi(),
        "QD3",
        elements,
        day,
        _RESTARTED,
        request=_QD3_REQUEST,
        category=category,
    ).level_by_code("QD3")
    assert tuple(
        line.monthly.value_at(day) for line in level.fixed_allowances[-2:]
    ) == (Decimal(paid[0]), Decimal(paid[1]))


def test_a_balance_stated_midmonth_cannot_absorb_the_step_already_paid() -> None:
    """The March 1 step reduces the February guarantee, not a March 15 award."""
    ccnl = load_ccnl("bancari-abi")
    day = date(2026, 3, 31)
    elements = (
        IndividualElement("ex_intesa_2007", Decimal(100), absorbable=True, as_of=_FEB),
        IndividualElement(
            "own", Decimal(200), as_of=date(2026, 3, 15), steps_only=True
        ),
    )
    level = with_individual_elements(
        ccnl, "QD3", elements, day, _RESTARTED, request=_QD3_REQUEST
    ).level_by_code("QD3")
    assert tuple(
        line.monthly.value_at(day) for line in level.fixed_allowances[-2:]
    ) == (Decimal("44.17"), Decimal(200))


@pytest.mark.parametrize(
    ("category", "paid"), [(None, "44.17"), (WorkerCategory.OPERAIO, "97.93")]
)
def test_the_decision_of_a_guarantee_reads_the_request_and_category(
    category: WorkerCategory | None, paid: str
) -> None:
    """100 less the 2.07 rise of the difference and, on that clock, 53.76."""
    ccnl = _abi()
    element = IndividualElement(
        "ex_intesa_2007", Decimal(100), absorbable=True, as_of=_FEB
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=replace(_QD3_REQUEST, individual_elements=(element,)),
            worker_category=category,
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code("QD3"),
                tctx=SimpleNamespace(pay=_MAR),
            ),
        ),
    )
    (decision,) = individual_element_decisions(ctx)
    assert decision.amount == Decimal(paid)
