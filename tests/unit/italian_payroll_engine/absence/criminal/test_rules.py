"""Guard the half-table factor, daily boundary and the agreement opt-in."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.criminal.models import SuspensionElements
from italian_payroll_engine.absence.criminal.rules import (
    lost_outside_tfr,
    named,
    named_suspension_quota,
    price,
    suspension_share,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.tfr.rules import tfr_beside_deduction
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_SCHOOL = load_ccnl("istruzione-ricerca-aran")
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_SCHOOL_TERMS = HourlyTerms(
    ccnl=_SCHOOL,
    level_code="COLLABORATORE_SCOLASTICO",
    employed=_MARCH,
    pay_chain=MonthlyPayChain(Decimal(1000), Decimal(100), ()),
)
_HEALTH_TERMS = HourlyTerms(ccnl=load_ccnl("sanita-aran"), employed=_MARCH)
_EVENT = AbsenceEvent(date(2026, 3, 10), Decimal(8), reason="criminal_case_suspension")
_PARTIAL_EVENT = replace(
    _EVENT, event_date=date(2026, 3, 9), end_date=date(2026, 3, 11)
)
_SHORT_EMPLOYMENT = replace(_HEALTH_TERMS, employed=(_MARCH[0], _EVENT.event_date))
_CALLER_CONTRADICTION = (
    "a named paid suspension cannot have a caller rate or no pay due"
)
_MISSING_WORKING_DAYS = "state the suspension's working days within each employed month"


def test_ata_whole_table_and_full_ria() -> None:
    """Half of 1100, plus 60 RIA, leaves a 490 deduction from 1100."""
    terms = replace(_SCHOOL_TERMS, level_code="COLLABORATORE_SCOLASTICO")
    event = replace(
        _EVENT, event_date=_MARCH[0], end_date=_MARCH[1], ria_monthly=Decimal(60)
    )
    assert named(event, terms)
    assert price(event, terms)[1][0].amount == Decimal("-490.00")
    teacher = replace(terms, level_code="DOCENTE_SECONDARIA")
    assert not named(event, teacher)
    assert not named(event, replace(terms, level_code=None))
    with pytest.raises(InvalidInputError, match="no criminal-case suspension rule"):
        price(event, teacher)


def _legacy_table(terms: HourlyTerms) -> HourlyTerms:
    """Preserve the previous table treatment for agreements using it.

    Returns:
        Terms with the legacy full-seniority payment rule.
    """
    ccnl = present(terms.ccnl)
    work = present(ccnl.work_rules)
    rule = present(work.criminal_suspension).model_copy(
        update={"table_includes_seniority": False, "seniority_whole": True}
    )
    contract = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"criminal_suspension": rule})}
    )
    return replace(terms, ccnl=contract)


def _with_divisor(terms: HourlyTerms, method: DailyDivisorMethod | None) -> HourlyTerms:
    """Set or omit the agreement's ordinary absence rule.

    Returns:
        Terms with the requested divisor, or without absence rules for None.
    """
    contract = present(terms.ccnl)
    work = present(contract.work_rules)
    absence = (
        None
        if method is None
        else present(work.absence_rules).model_copy(
            update={"daily_divisor_method": method}
        )
    )
    updated = contract.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": absence})}
    )
    return replace(terms, ccnl=updated)


def test_named_requires_a_suspension_clause() -> None:
    """The event reason alone does not establish a signed suspension rule."""
    work = present(_SCHOOL.work_rules).model_copy(update={"criminal_suspension": None})
    without_clause = _SCHOOL.model_copy(update={"work_rules": work})
    assert named(_EVENT, _SCHOOL_TERMS)
    assert not named(_EVENT, HourlyTerms())
    assert not named(_EVENT, replace(_SCHOOL_TERMS, ccnl=without_clause))


@pytest.mark.parametrize(
    ("terms", "event", "field", "message"),
    [
        pytest.param(
            HourlyTerms(),
            _EVENT,
            "reason",
            "the agreement has no criminal-case suspension rule",
            id="no-clause",
        ),
        pytest.param(
            _with_divisor(_SCHOOL_TERMS, DailyDivisorMethod.BY_26),
            _EVENT,
            "reason",
            None,
            id="incompatible-divisor",
        ),
        pytest.param(
            _with_divisor(_SCHOOL_TERMS, None),
            _EVENT,
            "reason",
            None,
            id="missing-divisor",
        ),
        pytest.param(
            _with_divisor(_HEALTH_TERMS, DailyDivisorMethod.BY_HOURLY),
            _EVENT,
            "reason",
            None,
            id="hourly-divisor",
        ),
        pytest.param(
            replace(_SCHOOL_TERMS, pay_chain=None),
            _EVENT,
            "reason",
            "the monthly salary table is required for the suspension",
            id="missing-salary",
        ),
        pytest.param(
            _SCHOOL_TERMS,
            replace(_EVENT, hourly_rate=Decimal(2)),
            "hourly_rate",
            _CALLER_CONTRADICTION,
            id="caller-rate",
        ),
        pytest.param(
            _SCHOOL_TERMS,
            replace(_EVENT, no_pay_due=True),
            "hourly_rate",
            _CALLER_CONTRADICTION,
            id="no-pay-due",
        ),
        pytest.param(
            _SCHOOL_TERMS,
            replace(_EVENT, suspends_accrual=True),
            "hourly_rate",
            _CALLER_CONTRADICTION,
            id="suspends-accrual",
        ),
        pytest.param(
            _HEALTH_TERMS,
            _PARTIAL_EVENT,
            "working_days",
            _MISSING_WORKING_DAYS,
            id="unstated-working-days",
        ),
        pytest.param(
            _SHORT_EMPLOYMENT,
            replace(_PARTIAL_EVENT, working_days=2),
            "working_days",
            _MISSING_WORKING_DAYS,
            id="working-days-outside-employment",
        ),
    ],
)
def test_price_rejects_missing_or_contradictory_facts(
    terms: HourlyTerms, event: AbsenceEvent, field: str, message: str | None
) -> None:
    """An invalid suspension names the field to correct rather than pricing it."""
    with pytest.raises(InvalidInputError) as rejected:
        price(event, terms)

    assert (rejected.value.field, rejected.value.feature) == (
        f"AbsenceEvent.{field}",
        "absence",
    )
    if message is not None:
        assert str(rejected.value) == message


@pytest.mark.parametrize(
    ("fixed_allowance", "deduction"),
    [
        pytest.param(0, "16.67", id="run-pay-fallback"),
        pytest.param(100, "20.00", id="monthly-allowance"),
    ],
)
def test_price_deducts_one_thirtieth_of_pay_not_retained_during_suspension(
    fixed_allowance: int, deduction: str
) -> None:
    """Keep 500 of the 1000 base plus 100 seniority, but no fixed allowance.

    Deduct (500 + fixed allowance) / 30 for a day, rounded to cents.
    """
    allowance = next(a for level in _SCHOOL.levels for a in level.fixed_allowances)
    parts = ((allowance, Decimal(fixed_allowance)),) if fixed_allowance else ()
    chain = MonthlyPayChain(Decimal(1000), Decimal(100), parts)
    terms = replace(
        _legacy_table(_SCHOOL_TERMS),
        pay_chain=chain,
        month_chain=chain if parts else None,
    )

    priced, (decision,), notices = price(_EVENT, terms)

    assert priced.hourly_rate == Decimal(deduction) / _EVENT.hours
    assert priced.no_pay_due is False
    assert decision.amount == -Decimal(deduction)
    assert decision.capability == "absence"
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule == f"{terms.ruleset}:work_rules.criminal_suspension"
    assert decision.inputs == {"table_share": Decimal("0.5"), "days": Decimal(1)}
    assert {notice.code for notice in notices} == {
        "criminal_suspension_accrual_reading",
        "criminal_suspension_ria_unstated",
        "criminal_suspension_family",
    }
    rule = present(present(_SCHOOL.work_rules).criminal_suspension)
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
            "criminal_suspension": rule.model_copy(
                update={"table_includes_seniority": False, "seniority_whole": False}
            )
        }
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(100), ())
    terms = HourlyTerms(
        ccnl=contract.model_copy(update={"work_rules": work}),
        level_code="COLLABORATORE_SCOLASTICO",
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
        level_code="COLLABORATORE_SCOLASTICO",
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


@pytest.mark.parametrize(
    ("levels", "includes_seniority", "deduction"),
    [
        ((), False, "650"),
        (("COLLABORATORE_SCOLASTICO",), False, "650"),
        (("DIRIGENTE",), False, "700"),
        ((), True, "700"),
    ],
    ids=["every-level", "its-level", "another-level", "with-the-scale"],
)
def test_the_elements_of_the_clause_take_the_share_of_the_table(
    levels: tuple[str, ...], deduction: str, *, includes_seniority: bool
) -> None:
    """Of 1000 + 100 steps + 100 differential + 100 RIA, 1300 a month.

    Half of 1000 + 100 and the steps whole are 650; without the differential
    600; half of 1000 + 100 + 100 is 600. The RIA is never halved here.
    """
    model = next(a for level in _SCHOOL.levels for a in level.fixed_allowances)
    held = tuple(
        (model.model_copy(update={"code": code, "individual": True}), Decimal(100))
        for code in ("differential", "ria")
    )
    work = present(_SCHOOL.work_rules)
    rule = present(work.criminal_suspension)
    clause = rule.model_copy(
        update={
            "table_includes_seniority": includes_seniority,
            "seniority_whole": True,
            "table_elements": SuspensionElements(
                codes=("differential",),
                level_codes=levels,
                provenance=rule.provenance,
            ),
        }
    )
    ccnl = _SCHOOL.model_copy(
        update={"work_rules": work.model_copy(update={"criminal_suspension": clause})}
    )
    terms = replace(
        _SCHOOL_TERMS,
        ccnl=ccnl,
        pay_chain=MonthlyPayChain(Decimal(1000), Decimal(100), held),
    )
    event = replace(_EVENT, event_date=_MARCH[0], end_date=_MARCH[1])

    assert price(event, terms)[1][0].amount == -Decimal(deduction)


@pytest.mark.parametrize(
    ("counted", "last", "lost"),
    [(False, 31, "90.00"), (True, 31, "60.00"), (True, 12, "6.00")],
    ids=["replaced-whole", "half-kept", "three-days"],
)
def test_the_tfr_base_keeps_out_what_it_never_had(
    lost: str, last: int, *, counted: bool
) -> None:
    """Of 60 and 30 out of the base and 40 in it, 90 are lost a month.

    The clause that counts the 60 pays half of them: 60 lost, three thirtieths
    of it for three days. The 40 never enter this amount.
    """
    model = next(a for level in _SCHOOL.levels for a in level.fixed_allowances)
    held = tuple(
        (
            model.model_copy(update={"code": code, "tfr_relevant": in_tfr}),
            Decimal(value),
        )
        for code, in_tfr, value in (
            ("pensionable", False, 60),
            ("risk", False, 30),
            ("fixed", True, 40),
        )
    )
    work = present(_SCHOOL.work_rules)
    rule = present(work.criminal_suspension)
    elements = SuspensionElements(codes=("pensionable",), provenance=rule.provenance)
    clause = rule.model_copy(update={"table_elements": elements if counted else None})
    ccnl = _SCHOOL.model_copy(
        update={"work_rules": work.model_copy(update={"criminal_suspension": clause})}
    )
    terms = replace(
        _SCHOOL_TERMS,
        ccnl=ccnl,
        chain=(chain := MonthlyPayChain(Decimal(1000), Decimal(0), held)),
        pay_chain=chain,
    )
    first = _MARCH[0] if last == 31 else date(2026, 3, 10)
    event = replace(_EVENT, event_date=first, end_date=date(2026, 3, last))
    assert lost_outside_tfr(event, terms) == Decimal(lost)
    beside = tfr_beside_deduction(event, price(event, terms)[0], terms)
    assert beside == -Decimal(lost)
