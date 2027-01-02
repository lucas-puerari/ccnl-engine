"""Individual pay agrees with the decision after seniority-step absorption."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual import rules
from italian_payroll_engine.compensation.individual.allowance.rules import (
    _absorbed,
    _offset_allowance,
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.individual.rules import (
    _amount_on,
    individual_element_decisions,
    monthly_on,
    with_individual_elements,
)
from italian_payroll_engine.compensation.individual.step.rules import (
    shared_absorption,
    step_increase,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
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
                ccnl=ccnl,
                level=level,
                tctx=SimpleNamespace(pay=_DAY),
                individual_decisions=None,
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


@pytest.mark.parametrize(
    ("level", "day", "left"),
    [
        ("QD3", date(2026, 2, 28), ("100", "150")),
        ("QD3", _MAR, ("0", "140.39")),
        ("3A4", _MAR, ("50.46", "150")),
    ],
)
def test_multiple_personal_steps_spend_only_one_rise(
    level: str, day: date, left: tuple[str, str]
) -> None:
    """109.61 goes to the first balance up to 100 and only 9.61 to the second."""
    fact = SeniorityFact(0, date(2022, 3, 15), SenioritySource.PAYSLIP)
    elements = (
        IndividualElement("one", Decimal(100), as_of=_FEB, steps_only=True),
        IndividualElement("two", Decimal(150), as_of=_FEB, steps_only=True),
    )
    request = replace(
        _QD3_REQUEST, seniority=fact, level_code=level, individual_elements=elements
    )
    changed = with_individual_elements(
        _abi(), level, elements, day, fact, request=request
    )
    lines = changed.level_by_code(level).fixed_allowances[-2:]
    assert tuple(line.monthly.value_at(day) for line in lines) == tuple(
        map(Decimal, left)
    )


@pytest.mark.parametrize(
    ("personal", "statement", "protected", "left"),
    [
        ("40.85", _FEB, None, ("99.99", "0")),
        ("40.86", _FEB, None, ("100", "0")),
        ("40.87", _FEB, None, ("100", "0.01")),
        ("38.78", _FEB, None, ("97.93", "0")),
        ("38.79", _FEB, None, ("97.93", "0")),
        ("38.80", _FEB, None, ("97.94", "0")),
        ("40.85", _MAR, None, ("97.93", "40.85")),
        ("40.85", _FEB, _MAR, ("97.93", "40.85")),
        ("40.85", _FEB, date(2026, 3, 2), ("99.99", "0")),
    ],
)
def test_table_rise_caps_both_personal_and_guarantee_absorption(
    personal: str, statement: date, protected: date | None, left: tuple[str, str]
) -> None:
    """A 40.86 raise goes to personal pay then to the guarantee up to 2.07."""
    ccnl = _abi()
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"minimum_not_absorbed_from": protected}
            )
        }
    )
    elements = (
        IndividualElement("ex_intesa_2007", Decimal(100), absorbable=True, as_of=_FEB),
        IndividualElement("own", Decimal(personal), absorbable=True, as_of=statement),
    )
    changed = with_individual_elements(ccnl, "QD3", elements, _MAR)
    lines = changed.level_by_code("QD3").fixed_allowances[-2:]
    assert tuple(line.monthly.value_at(_MAR) for line in lines) == tuple(
        map(Decimal, left)
    )


@pytest.mark.parametrize(
    ("end_day", "adjustment", "step", "personal"),
    [
        (14, 0, "0", "200"),
        (15, 0, "109.61", "90.39"),
        (15, -1, "0", "200"),
        (15, 1, "109.61", "200"),
    ],
)
def test_nomination_pay_and_absorption_share_the_time_limit(
    end_day: int, adjustment: int, step: str, personal: str
) -> None:
    """The hire clock is 73+ months but nomination reaches 48 on 15 March.

    A delay moves the step to April, after departure. An advance pays it
    in February, when the balance was stated, so there is no absorption.
    """
    fact = replace(_RESTARTED, step_months_adjustment=adjustment)
    balance = IndividualElement("one", Decimal(200), as_of=_FEB, steps_only=True)
    request = replace(
        _QD3_REQUEST,
        employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, end_day)),
        seniority=fact,
        individual_elements=(balance,),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert ctx.regular_chain.seniority == Decimal(step)
    assert {a.code: amt for a, amt in ctx.regular_chain.allowances}[
        balance.code
    ] == Decimal(personal)
    (decision,) = individual_element_decisions(ctx)
    assert decision.amount == Decimal(personal)


def test_protected_elements_never_claim_a_rise() -> None:
    """A dated but non-absorbable balance does not enter the allocation."""
    protected = IndividualElement("own", Decimal(100), as_of=_FEB)
    assert shared_absorption(_abi(), "QD3", (protected,), _MAR, None, None, None) == {}


def test_absorption_needs_an_ordinary_minimum_on_the_statement_date() -> None:
    """An ordinary balance cannot be priced before the first ABI table."""
    element = IndividualElement(
        "own", Decimal(100), absorbable=True, as_of=date(2010, 1, 1)
    )
    with pytest.raises(InvalidInputError, match="QD3 has no minimo to absorb from"):
        shared_absorption(_abi(), "QD3", (element,), _MAR, None, None, None)


def test_a_pay_cut_or_gap_cannot_absorb_ordinary_personal_pay() -> None:
    """Only a proved positive rise counts, not a cut or a missing wage."""
    ccnl = _abi()
    start = date(2026, 1, 1)
    apr, may, jun = (date(2026, m, 1) for m in (4, 5, 6))
    minima = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=start, valid_until=_MAR, value=Decimal(100)),
            ValidityPeriod(valid_from=_MAR, valid_until=apr, value=Decimal(90)),
            ValidityPeriod(
                valid_from=apr, valid_until=may, gap_kind=SalaryGapKind.MISSING
            ),
            ValidityPeriod(valid_from=may, valid_until=jun, value=Decimal(88)),
            ValidityPeriod(valid_from=jun, valid_until=None, value=Decimal(100)),
        )
    )
    level = ccnl.level_by_code("QD4").model_copy(update={"base_salary": minima})
    ccnl = ccnl.model_copy(
        update={"levels": (level, *[lv for lv in ccnl.levels if lv.code != "QD4"])}
    )
    personal = IndividualElement("own", Decimal(50), absorbable=True, as_of=_FEB)
    assert shared_absorption(ccnl, "QD4", (personal,), may, None, None, None) == {
        "own": Decimal(0)
    }
    assert shared_absorption(ccnl, "QD4", (personal,), jun, None, None, None) == {
        "own": Decimal(12)
    }
    with pytest.raises(InvalidInputError, match="QD4 has no minimo to absorb from"):
        shared_absorption(
            ccnl, "QD4", (replace(personal, as_of=apr),), jun, None, None, None
        )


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
                individual_decisions=None,
            ),
        ),
    )
    (decision,) = individual_element_decisions(ctx)
    assert decision.amount == Decimal(paid)
