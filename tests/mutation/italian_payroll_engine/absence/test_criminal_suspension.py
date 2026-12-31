"""Guard the half-table factor, daily boundary and the agreement opt-in."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.criminal.rules import (
    named,
    named_suspension_quota,
    price,
    suspension_share,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def _school(start: int, end: int, *, ria: Decimal | None = None) -> Decimal:
    """Return the positive deduction from a dated suspension in March.

    Returns:
        The amount withheld from the month's salary.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, start),
            Decimal(160),
            end_date=date(2026, 3, end),
            reason="criminal_case_suspension",
            ria_monthly=ria,
        ),
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    return result.unpaid_absence_deduction


def test_factor_sign_and_daily_boundary() -> None:
    """Half of EUR 1,514.59 remains; EUR 88.80 accessory is lost."""
    assert _school(1, 31) == Decimal("846.09")
    assert _school(1, 10) == Decimal("282.03")
    assert _school(1, 11) == Decimal("310.23")
    assert _school(1, 10, ria=Decimal(60)) == Decimal("262.03")


def test_unconfigured_agreement_does_not_apply_the_rule() -> None:
    """A reason without a rule must not become a general 50% pay cut."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(8),
            hourly_rate=Decimal(0),
            reason="criminal_case_suspension",
            no_pay_due=False,
            suspends_accrual=False,
        ),
    )
    assert result.unpaid_absence_deduction == Decimal(0)


@pytest.mark.parametrize("value", [Decimal(-1), Decimal("NaN")])
def test_invalid_ria_is_not_accepted(value: Decimal) -> None:
    """The caller cannot invert or make the indemnity undefined."""
    with pytest.raises(InvalidInputError):
        AbsenceEvent(date(2026, 3, 10), Decimal(8), ria_monthly=value)


def test_rule_requires_its_own_agreement_and_day_quota() -> None:
    """The signed rule must not verify an absent or different daily quota."""
    event = AbsenceEvent(
        date(2026, 3, 10), Decimal(8), reason="criminal_case_suspension"
    )
    contract = load_ccnl("istruzione-ricerca-aran")
    assert contract.work_rules is not None
    assert not named(event, HourlyTerms())
    with pytest.raises(InvalidInputError) as missing_rule:
        price(event, HourlyTerms())
    assert (missing_rule.value.field, missing_rule.value.feature) == (
        "AbsenceEvent.reason",
        "absence",
    )
    assert not named(
        event,
        HourlyTerms(
            ccnl=contract.model_copy(
                update={
                    "work_rules": contract.work_rules.model_copy(
                        update={"criminal_suspension": None}
                    )
                }
            )
        ),
    )
    assert contract.work_rules.absence_rules is not None
    broken = contract.work_rules.model_copy(
        update={
            "absence_rules": contract.work_rules.absence_rules.model_copy(
                update={
                    "daily_divisor_method": DailyDivisorMethod.BY_26,
                }
            ),
        }
    )
    with pytest.raises(InvalidInputError) as wrong_divisor:
        named_suspension_quota(
            event, HourlyTerms(ccnl=contract.model_copy(update={"work_rules": broken}))
        )
    assert wrong_divisor.value.field == "AbsenceEvent.reason"
    missing = contract.work_rules.model_copy(update={"absence_rules": None})
    with pytest.raises(InvalidInputError):
        price(
            event, HourlyTerms(ccnl=contract.model_copy(update={"work_rules": missing}))
        )


def test_bad_event_or_missing_salary_cannot_silently_change_pay() -> None:
    """Explicit contrary facts and absent pay chain are not a zero deduction."""
    contract = load_ccnl("istruzione-ricerca-aran")
    basis = HourlyTerms(ccnl=contract)
    event = AbsenceEvent(
        date(2026, 3, 10), Decimal(8), reason="criminal_case_suspension"
    )
    with pytest.raises(InvalidInputError) as missing_salary:
        price(event, basis)
    assert (missing_salary.value.field, missing_salary.value.feature) == (
        "AbsenceEvent.reason",
        "absence",
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(100), ())
    basis = replace(
        basis,
        month_chain=chain,
        pay_chain=chain,
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
    )
    for changed in (
        replace(event, hourly_rate=Decimal(2)),
        replace(event, no_pay_due=True),
        replace(event, suspends_accrual=True),
    ):
        with pytest.raises(InvalidInputError) as contradiction:
            price(changed, basis)
        assert (contradiction.value.field, contradiction.value.feature) == (
            "AbsenceEvent.hourly_rate",
            "absence",
        )
    priced, (decision,), notices = price(event, replace(basis, month_chain=None))
    assert priced.hourly_rate == Decimal("16.67") / Decimal(8)
    assert priced.no_pay_due is False
    assert decision.amount == Decimal("-16.67")
    assert decision.rule == f"{basis.ruleset}:work_rules.criminal_suspension"
    assert decision.inputs == {"table_share": Decimal("0.5"), "days": Decimal(1)}
    assert {notice.code for notice in notices} == {
        "criminal_suspension_accrual_reading",
        "criminal_suspension_ria_unstated",
        "criminal_suspension_family",
    }
    assert contract.work_rules is not None
    rule = contract.work_rules.criminal_suspension
    assert rule is not None
    for notice in notices:
        assert notice.capability == "absence"
        assert notice.source == rule.provenance.location
        assert notice.status is CalculationStatus.PROVISIONAL
        assert notice.cause is IssueCause.CONDITION
        assert notice.blocks is False


def test_month_bounds_and_optional_seniority_rule() -> None:
    """A 31-day month is one quota; February's 28 days are also one."""
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(8),
        end_date=date(2026, 3, 31),
        reason="criminal_case_suspension",
    )
    assert suspension_share(event, None) == (Decimal(0), 0)
    assert suspension_share(event, (date(2026, 3, 2), date(2026, 3, 31))) == (
        Decimal(1),
        30,
    )
    assert suspension_share(event, (date(2026, 3, 1), date(2026, 3, 10))) == (
        Decimal(1),
        10,
    )
    assert suspension_share(event, (date(2026, 3, 3), date(2026, 3, 12))) == (
        Decimal(1),
        10,
    )
    assert suspension_share(event, (date(2026, 2, 1), date(2026, 2, 28))) == (
        Decimal(0),
        0,
    )
    contract = load_ccnl("istruzione-ricerca-aran")
    assert contract.work_rules is not None
    rule = contract.work_rules.criminal_suspension
    assert rule is not None
    work = contract.work_rules.model_copy(
        update={
            "criminal_suspension": rule.model_copy(update={"seniority_whole": False})
        }
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(100), ())
    terms = HourlyTerms(
        ccnl=contract.model_copy(update={"work_rules": work}),
        pay_chain=chain,
        month_chain=chain,
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
    )
    priced, _, _ = price(event, terms)
    assert priced.hourly_rate == Decimal(600) / Decimal(8)


def test_working_day_quota_prices_a_partial_month_and_caps_at_one() -> None:
    """The signed divisor of 26 is applied to payable, not calendar days."""
    terms = HourlyTerms(
        ccnl=load_ccnl("sanita-aran"),
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
    )
    event = AbsenceEvent(date(2026, 3, 1), Decimal(80), end_date=date(2026, 3, 30))
    assert named_suspension_quota(replace(event, working_days=25), terms) == (
        Decimal(25) / 26,
        30,
    )
    assert named_suspension_quota(replace(event, working_days=27), terms) == (
        Decimal(1),
        30,
    )
    whole = replace(event, end_date=date(2026, 3, 31))
    assert named_suspension_quota(whole, terms) == (Decimal(1), 31)
    assert named_suspension_quota(whole, replace(terms, employed=None)) == (
        Decimal(0),
        0,
    )


def test_partial_working_day_quota_needs_days_for_the_employed_month() -> None:
    """A partial dated span cannot silently be treated as calendar days."""
    terms = HourlyTerms(
        ccnl=load_ccnl("sanita-aran"),
        employed=(date(2026, 3, 1), date(2026, 3, 10)),
    )
    event = AbsenceEvent(date(2026, 3, 9), Decimal(12), end_date=date(2026, 3, 11))
    for given in (event, replace(event, working_days=2)):
        with pytest.raises(InvalidInputError) as rejected:
            named_suspension_quota(given, terms)
        assert (rejected.value.field, rejected.value.feature) == (
            "AbsenceEvent.working_days",
            "absence",
        )


def test_working_day_quota_needs_a_daily_divisor() -> None:
    """Opting in cannot manufacture a daily quota from an hourly method."""
    contract = load_ccnl("sanita-aran")
    assert contract.work_rules is not None
    assert contract.work_rules.absence_rules is not None
    absence = contract.work_rules.absence_rules.model_copy(
        update={"daily_divisor_method": DailyDivisorMethod.BY_HOURLY}
    )
    work = contract.work_rules.model_copy(update={"absence_rules": absence})
    terms = HourlyTerms(ccnl=contract.model_copy(update={"work_rules": work}))
    with pytest.raises(InvalidInputError) as rejected:
        named_suspension_quota(AbsenceEvent(date(2026, 3, 9), Decimal(6)), terms)
    assert (rejected.value.field, rejected.value.feature) == (
        "AbsenceEvent.reason",
        "absence",
    )


@pytest.mark.parametrize(
    ("ria", "deduction", "reduced"), [("0", "300", True), ("600", "0", False)]
)
def test_price_limits_the_monthly_difference_to_run_pay(
    ria: str, deduction: str, reduced: bool
) -> None:
    """Half of 1000 is retained; the run pays at most 200 + 40 + 60."""
    contract = load_ccnl("istruzione-ricerca-aran")
    allowance = next(a for level in contract.levels for a in level.fixed_allowances)
    clause = contract.parameters.thirteenth_reduced_pay
    assert clause is not None
    parameters = contract.parameters.model_copy(
        update={
            "thirteenth_reduced_pay": clause.model_copy(update={"enabled": reduced})
        }
    )
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(8),
        end_date=date(2026, 3, 31),
        ria_monthly=Decimal(ria),
    )
    terms = HourlyTerms(
        ccnl=contract.model_copy(update={"parameters": parameters}),
        month_chain=MonthlyPayChain(Decimal(1000), Decimal(0), ()),
        pay_chain=MonthlyPayChain(
            Decimal(200), Decimal(40), ((allowance, Decimal(60)),)
        ),
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
    )
    settled, (decision,), notices = price(event, terms)
    assert settled.hourly_rate == Decimal(deduction) / 8
    assert decision.amount == -Decimal(deduction)
    accrual, family = notices
    assert accrual.code == "criminal_suspension_accrual_reading"
    assert family.code == "criminal_suspension_family"
    assert ("reduced in proportion" in accrual.message.casefold()) is reduced
