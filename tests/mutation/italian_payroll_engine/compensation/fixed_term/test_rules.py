"""Operai agricoli a tempo determinato (OTD), CCNL 23 May 2022 art. 50.

The OTD is paid the salario of the hours worked (monthly over 169) and a
terzo elemento of 30.44% on it "quale corrispettivo" of the festività, the
ferie, the tredicesima and the quattordicesima, outside the TFR base
(art. 58: "il TFR non si calcola sul terzo elemento").  Area 2,
January 2026: salario 1,330.25; 120 hours pay 1,330.25 / 169 x 120 =
944.556 -> 944.56, terzo elemento 944.56 x 0.3044 = 287.524 -> 287.52.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.fixed_term.rules import (
    overtime_hours,
    with_fixed_term_pay,
)
from italian_payroll_engine.compensation.fixed_term.tfr.rules import overtime_tfr
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_CCNL_ID = "operai-agricoli-florovivaisti"


def _employment(contract: object) -> Employment:
    return Employment(
        ccnl_id=_CCNL_ID,
        level_code="Area2",
        category=WorkerCategory.OPERAIO,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=contract,  # type: ignore[arg-type]
    )


def _pay(contract: object) -> dict[str, Decimal]:
    result = regular_period(
        employment=_employment(contract),
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(120)),
    )
    return {i.item_id.removesuffix("-regular"): i.amount for i in result.pay_items}


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_an_otd_is_paid_the_hours_and_the_terzo_elemento() -> None:
    """944.56 for the hours, 287.52 of terzo elemento, TFR 8.63% of the hours."""
    pay = _pay(FixedTerm())
    assert pay["base_salary_2026-01"] == Decimal("944.56")
    assert pay["terzo_elemento_2026-01"] == Decimal("287.52")
    assert pay["tfr_2026-01"] == Decimal("81.52")  # 944.56 x 8.63%


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_an_oti_keeps_the_monthly_pay() -> None:
    """The permanent operaio is paid the month and no terzo elemento."""
    pay = _pay(Permanent())
    assert pay["base_salary_2026-01"] == Decimal("1330.25")
    assert "terzo_elemento_2026-01" not in pay


def test_the_otd_accrues_no_extra_month_and_no_leave() -> None:
    """Twelve monthly payments and no leave for the OTD but the banked hours."""
    ccnl = with_fixed_term_pay(load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, FixedTerm())
    assert ccnl.parameters.additional_months.value_at(date(2026, 1, 1)) == 12
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is not None
    assert ccnl.work_rules.leave_rules.buckets == {LeaveBucket.BANCA_ORE}

    other = with_fixed_term_pay(
        load_ccnl("cooperative-consorzi-agricoli"), WorkerCategory.OPERAIO, FixedTerm()
    )
    assert other.work_rules is not None
    assert other.work_rules.leave_rules is None


def test_an_impiegato_or_a_permanent_operaio_is_unchanged() -> None:
    """The rule covers the fixed-term operai only."""
    ccnl = load_ccnl(_CCNL_ID)
    assert with_fixed_term_pay(ccnl, WorkerCategory.IMPIEGATO, FixedTerm()) is ccnl
    assert with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, Permanent()) is ccnl


def test_a_ccnl_without_the_rule_is_unchanged() -> None:
    """Commercio sets no fixed-term pay."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, FixedTerm()) is ccnl


def test_the_thirteenth_of_an_otd_is_refused() -> None:
    """The tredicesima is in the terzo elemento: no thirteenth run."""
    hired = date(2026, 1, 1)
    with pytest.raises(OutOfScopeError, match="thirteenth in a percentage"):
        PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.thirteenth(2026, 12),
                payment_date=date(2026, 12, 15),
                employment=Employment(
                    ccnl_id=_CCNL_ID,
                    level_code="Area2",
                    category=WorkerCategory.OPERAIO,
                    contract_type=FixedTerm(),
                    employment_period=EmploymentPeriod(hired, None),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                ),
                employer=EmployerProfile(headcount=Headcount(10)),
            )
        )


def test_a_ccnl_without_work_rules_keeps_none() -> None:
    """The pay applies; there are no leave rules to drop."""
    bare = load_ccnl(_CCNL_ID).model_copy(update={"work_rules": None})
    ccnl = with_fixed_term_pay(bare, WorkerCategory.OPERAIO, FixedTerm())
    assert ccnl.work_rules is None
    assert ccnl.parameters.hourly_pay is not None


@pytest.mark.census("cooperative-consorzi-agricoli")
def test_a_cooperative_otd_is_paid_the_hours_and_the_terzo_elemento() -> None:
    """Cooperative e consorzi agricoli, art. 60 (verbale 2024, p. 14)."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    level = ccnl.level_by_code("5")
    hourly = level.base_salary.value_at(date(2026, 1, 1)) / Decimal(169)
    result = regular_period(
        employment=Employment(
            ccnl_id="cooperative-consorzi-agricoli",
            level_code="5",
            category=WorkerCategory.OPERAIO,
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=FixedTerm(),
        ),
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(100)),
    )
    pay = {i.item_id.removesuffix("-regular"): i.amount for i in result.pay_items}
    paid = (hourly * 100).quantize(Decimal("0.01"))
    assert pay["base_salary_2026-01"] == paid
    assert pay["terzo_elemento_2026-01"] == (paid * Decimal("0.3044")).quantize(
        Decimal("0.01")
    )
    # Art. 66: 8.63% of the minimo of the hours, without the terzo elemento.
    assert pay["tfr_2026-01"] == (paid * Decimal("0.0863")).quantize(Decimal("0.01"))


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_terzo_elemento_is_paid_on_the_overtime_hours() -> None:
    """Art. 44: also on the overtime hours, at the ordinary measure.

    120 hours worked and 10 of overtime: the base of the terzo elemento is
    944.56 x 130 / 120 = 1,023.273 -> 1,023.27, times 30.44% = 311.48.
    """
    result = regular_period(
        employment=_employment(FixedTerm()),
        current_year=employment_only(),
        events=(
            OvertimeEvent(date(2026, 1, 15), Decimal(10), hourly_rate=Decimal("7.87")),
        ),
        ordinary_hours_worked=ContributableHours(Decimal(120)),
    )
    pay = {i.item_id.removesuffix("-regular"): i.amount for i in result.pay_items}
    assert pay["terzo_elemento_2026-01"] == Decimal("311.48")


def test_overtime_hours_count_only_for_the_fixed_term_pay() -> None:
    """A permanent operaio, or a CCNL without the rule, adds no hours."""
    events = (OvertimeEvent(date(2026, 1, 15), Decimal(10)),)
    ccnl = load_ccnl(_CCNL_ID)
    assert overtime_hours(ccnl, events) == 0
    otd = with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, FixedTerm())
    assert overtime_hours(otd, events) == 10
    assert overtime_hours(load_ccnl("commercio-confcommercio"), events) == 0


def _tfr(*, non_occasional: bool) -> Decimal:
    event = OvertimeEvent(
        date(2026, 1, 15),
        Decimal(10),
        hourly_rate=Decimal("7.87"),
        non_occasional=non_occasional,
    )
    result = regular_period(
        employment=_employment(FixedTerm()),
        current_year=employment_only(),
        events=(event,),
        ordinary_hours_worked=ContributableHours(Decimal(120)),
    )
    return next(i.amount for i in result.pay_items if i.item_id.startswith("tfr_"))


def test_non_occasional_overtime_accrues_ten_percent_tfr() -> None:
    """Art. 58: 10% of the salario of the non-occasional overtime hours.

    1,330.25 / 169 x 10 hours x 10% = 7.871 -> 7.87 on top of the 8.63%.
    """
    assert _tfr(non_occasional=True) - _tfr(non_occasional=False) == Decimal("7.87")


def test_overtime_tfr_counts_only_non_occasional_otd_hours() -> None:
    """Occasional hours, a permanent operaio and other CCNLs accrue none."""
    day = date(2026, 1, 15)
    hours = OvertimeEvent(day, Decimal(10), non_occasional=True)
    occasional = OvertimeEvent(day, Decimal(10))
    ccnl = load_ccnl(_CCNL_ID)
    otd = with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, FixedTerm())
    level = otd.level_by_code("Area2")
    assert overtime_tfr(otd, level, (hours, occasional, object()), day) == Decimal(
        "7.87"
    )
    assert overtime_tfr(otd, level, (occasional,), day) == 0
    assert overtime_tfr(ccnl, level, (hours,), day) == 0
    commercio = load_ccnl("commercio-confcommercio")
    assert overtime_tfr(commercio, commercio.levels[0], (hours,), day) == 0


@pytest.mark.census("cooperative-consorzi-agricoli")
def test_a_cooperative_otd_accrues_the_tfr_on_continuous_overtime() -> None:
    """Cooperative agricole, art. 66 p. 86: 8.63% on the overtime hours.

    Only when the overtime has 'costanza e continuità': minimo / 169 x 10
    hours x 8.63%.
    """
    ccnl = with_fixed_term_pay(
        load_ccnl("cooperative-consorzi-agricoli"), WorkerCategory.OPERAIO, FixedTerm()
    )
    level = ccnl.level_by_code("5")
    day = date(2026, 1, 15)
    hourly = level.base_salary.value_at(day) / Decimal(169)
    expected = (hourly * 10 * Decimal("0.0863")).quantize(Decimal("0.01"))
    events = (OvertimeEvent(day, Decimal(10), non_occasional=True),)
    assert overtime_tfr(ccnl, level, events, day) == expected
    assert expected > 0


def test_the_hours_of_an_otd_have_a_tfr_and_supplements_of_their_own() -> None:
    """The overtime has its 10%, the hours of a holiday are among those worked."""
    plain = load_ccnl(_CCNL_ID)
    own = with_fixed_term_pay(plain, WorkerCategory.OPERAIO, FixedTerm())
    assert plain.work_rules is not None
    assert own.work_rules is not None
    assert own.work_rules.supplement_tfr is not None
    assert plain.work_rules.supplement_tfr is not None
    assert own.work_rules.supplement_tfr.overtime is SupplementTfr.EXCLUDED
    assert own.work_rules.supplement_tfr.premiums is SupplementTfr.EXCLUDED
    assert plain.work_rules.supplement_tfr.overtime is SupplementTfr.IF_REGULAR
    assert plain.work_rules.time_supplements is not None
    assert own.work_rules.time_supplements is not None
    before = plain.work_rules.time_supplements.supplement_bands
    after = own.work_rules.time_supplements.supplement_bands
    assert True in {b.paid_apart for b in before}
    assert {b.paid_apart for b in after} == {False}
    assert [b.code for b in after] == [b.code for b in before]


@pytest.mark.parametrize(
    ("change", "work", "kept"),
    [
        ({"overtime_tfr_rate": None}, {}, "supplement_tfr"),
        ({}, {"supplement_tfr": None}, "supplement_tfr"),
        ({"holiday_hours_in_worked": False}, {}, "time_supplements"),
        ({}, {"time_supplements": None}, "time_supplements"),
    ],
    ids=["no-rate", "no-tfr-clause", "hours-apart", "no-supplements"],
)
def test_a_clause_the_rule_does_not_touch(
    change: dict[str, object], work: dict[str, object], kept: str
) -> None:
    """Without the 10% or the hours among those worked the clause stays."""
    ccnl = load_ccnl(_CCNL_ID)
    rule = ccnl.parameters.fixed_term_pay
    assert rule is not None
    assert ccnl.work_rules is not None
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"fixed_term_pay": rule.model_copy(update=change)}
            ),
            "work_rules": ccnl.work_rules.model_copy(update=work),
        }
    )
    own = with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, FixedTerm())

    assert getattr(own.work_rules, kept) == getattr(ccnl.work_rules, kept)


def test_an_otd_paid_as_a_permanent_keeps_the_ccnl() -> None:
    """Arts. 21-22: the monthly pay, the ferie and the holidays of an operaio OTI."""
    ccnl = load_ccnl(_CCNL_ID)
    contract = FixedTerm(renewals=0, paid_as_permanent=True)

    assert with_fixed_term_pay(ccnl, WorkerCategory.OPERAIO, contract) is ccnl


@pytest.mark.parametrize(
    "ccnl_id", ["cooperative-consorzi-agricoli", "commercio-confcommercio"]
)
def test_no_clause_lets_an_employer_pay_as_a_permanent(ccnl_id: str) -> None:
    """Refused with the pay of a fixed term and no clause, and without that pay."""
    contract = FixedTerm(renewals=0, paid_as_permanent=True)

    with pytest.raises(InvalidInputError) as raised:
        with_fixed_term_pay(load_ccnl(ccnl_id), WorkerCategory.OPERAIO, contract)

    error = raised.value
    assert (error.field, error.feature) == (
        "FixedTerm.paid_as_permanent",
        "base_salary",
    )
    assert str(error).startswith(
        "FixedTerm.paid_as_permanent must be false: no clause of the CCNL lets the "
        "employer choose it; got True"
    )
