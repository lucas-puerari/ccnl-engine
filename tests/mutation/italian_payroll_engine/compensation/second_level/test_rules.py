"""Second-level elements through a run of Commercio Confcommercio, 4th level.

A company agreement of 50 EUR a month is paid as a fixed allowance of the
level: it enters the gross, the TFR base and the extra months, and the run
records one decision under ``company_supplement``.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.second_level.rules import (
    second_level_decisions,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SecondLevelAgreement,
    SecondLevelElement,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.results import AccountKind, DecisionOrigin

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2025, 1, 1)
_COMPANY = SecondLevelElement(
    "premio_presenza", Decimal(50), SecondLevelAgreement.COMPANY, date(2026, 1, 1)
)


def _run(*elements: SecondLevelElement, run: PayrollRun | None = None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 3),
            payment_date=date(2026, 12, 27) if run is not None else date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(60),
                provincial_pay_element=False,
                second_level_elements=elements,
            ),
        )
    )


def _tfr(result: PeriodResult) -> Decimal:
    entries = result.ledger_entries
    return sum(
        (e.amount for e in entries if e.account is AccountKind.TFR_ACCRUAL), Decimal(0)
    )


def test_a_company_element_is_paid_as_an_allowance_of_the_level() -> None:
    """50 EUR more gross, a larger TFR accrual and one decision."""
    without, with_element = _run(), _run(_COMPANY)

    assert with_element.period_gross - without.period_gross == Decimal(50)
    assert _tfr(with_element) > _tfr(without)
    (decision,) = [
        d for d in with_element.decisions if d.capability == "company_supplement"
    ]
    assert decision.reason_code == "caller_supplied_amount"
    assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
    assert decision.amount == Decimal(50)


def test_an_element_outside_its_levels_or_period_is_not_paid() -> None:
    """A level it does not list, or a day after it ends, pays nothing."""
    other_level = SecondLevelElement(
        "premio",
        Decimal(50),
        SecondLevelAgreement.TERRITORIAL,
        date(2026, 1, 1),
        levels=("1",),
    )
    ended = SecondLevelElement(
        "vecchio",
        Decimal(50),
        SecondLevelAgreement.COMPANY,
        date(2025, 1, 1),
        date(2025, 12, 31),
    )
    baseline = _run().period_gross
    assert _run(other_level).period_gross == baseline
    assert _run(ended).period_gross == baseline


def test_an_element_kept_off_the_tfr_base_does_not_accrue_tfr() -> None:
    """tfr_relevant false: no TFR quota, but the 0.50% offset still grows.

    The element stays in the INPS base, so the additional 0.50% contribution
    (art. 3 L. 297/1982) taken from the TFR accrual grows by 0.25 EUR.
    """
    off = SecondLevelElement(
        "rimborso",
        Decimal(50),
        SecondLevelAgreement.COMPANY,
        date(2026, 1, 1),
        tfr_relevant=False,
    )
    assert _tfr(_run()) - _tfr(_run(off)) == Decimal("0.25")


def test_company_and_territorial_decisions_record_the_entire_agreement() -> None:
    """The employer's 50 and 23 EUR monthly elements need separate provenance.

    A second-level agreement is supplied by the employer, not by the CCNL
    tables: its full-time monthly amount, start date and eligible levels
    must remain visible on the decision even when the pay run is later dated.
    """
    territorial = SecondLevelElement(
        "territoriale",
        Decimal(23),
        SecondLevelAgreement.TERRITORIAL,
        date(2026, 2, 1),
        levels=("4", "5"),
    )
    decisions = tuple(
        d
        for d in _run(_COMPANY, territorial).decisions
        if d.capability in {"company_supplement", "territorial_supplement"}
    )
    assert decisions == (
        CalculationDecision(
            capability="company_supplement",
            status=CalculationStatus.FINAL,
            reason_code="caller_supplied_amount",
            rule="request:employer.second_level_elements.premio_presenza",
            rule_version="request",
            inputs={
                "fields": "monthly",
                "monthly": "50",
                "element": "premio_presenza",
                "valid_from": "2026-01-01",
                "levels": "all",
            },
            amount=Decimal(50),
            origin=DecisionOrigin.CALLER_SUPPLIED,
        ),
        CalculationDecision(
            capability="territorial_supplement",
            status=CalculationStatus.FINAL,
            reason_code="caller_supplied_amount",
            rule="request:employer.second_level_elements.territoriale",
            rule_version="request",
            inputs={
                "fields": "monthly",
                "monthly": "23",
                "element": "territoriale",
                "valid_from": "2026-02-01",
                "levels": "4,5",
            },
            amount=Decimal(23),
            origin=DecisionOrigin.CALLER_SUPPLIED,
        ),
    )


@pytest.mark.parametrize(("level", "expected"), [("4", (Decimal(50),)), ("5", ())])
def test_a_declared_level_can_qualify_without_a_chain_allowance(
    level: str, expected: tuple[Decimal, ...]
) -> None:
    """The level opens the €50 decision on its first effective day."""
    element = replace(_COMPANY, levels=("4",))
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(tctx=SimpleNamespace(pay=element.valid_from)),
            regular_chain=MonthlyPayChain(Decimal(1000), Decimal(0), ()),
            request=SimpleNamespace(
                level_code=level,
                employer=SimpleNamespace(second_level_elements=(element,)),
            ),
        ),
    )

    assert tuple(d.amount for d in second_level_decisions(ctx)) == expected


def test_twelve_month_agreement_does_not_pay_a_thirteenth_share() -> None:
    """An agreement excluding extra months pays 50 EUR in March, zero in the 13th.

    The employer's second-level element is a fixed allowance of the level;
    its extra_months=False clause limits it to twelve ordinary payments.
    A separate 23 EUR element including extra months still pays in December.
    """
    twelve = SecondLevelElement(
        "dodici",
        Decimal(50),
        SecondLevelAgreement.COMPANY,
        date(2026, 1, 1),
        extra_months=False,
    )
    fourteen = SecondLevelElement(
        "quattordici",
        Decimal(23),
        SecondLevelAgreement.TERRITORIAL,
        date(2026, 1, 1),
        extra_months=True,
    )
    regular = _run(twelve, fourteen)
    thirteenth = _run(twelve, fourteen, run=PayrollRun.thirteenth(2026, 12))
    assert regular.period_gross - _run().period_gross == Decimal(73)
    paid = {
        code: sum(
            (item.amount for item in thirteenth.pay_items if code in item.item_id),
            Decimal(0),
        )
        for code in ("dodici", "quattordici")
    }
    assert paid == {"dodici": Decimal(0), "quattordici": Decimal(23)}


def test_two_elements_with_one_code_are_rejected() -> None:
    """The code names the earning: it is unique within the employer."""
    with pytest.raises(InvalidInputError, match="share a code"):
        EmployerProfile(
            headcount=Headcount(1), second_level_elements=(_COMPANY, _COMPANY)
        )
