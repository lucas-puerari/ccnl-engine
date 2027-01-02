"""Daily pay used by the medical permit when February pay is missing."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.permit.allowance.rules import (
    hourly_marriage_pay,
    medical_base,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    LeaveHours,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


def test_medical_base_uses_current_pay_when_prior_pay_is_missing() -> None:
    """INPS circ. 152/2025: RMGG over eight hours, using current pay provisionally."""
    event = DisabilityPermitEvent(
        (), (LeaveHours(date(2026, 3, 2), Decimal(2)),), kind=InsuredPermitKind.MEDICAL
    )
    terms = present(event_context(_req(3, category=WorkerCategory.IMPIEGATO)).insured)
    base, (issue,) = medical_base(event, terms, present(terms.pay))
    assert issue.capability == "disability_permits"
    assert issue.message.startswith(
        "INPS pays the hours on the average daily pay of the month before "
        "(DisabilityPermitEvent.permit_base_pay)"
    )
    # The current EUR 2158.26 plus its thirteenth rateo is divided by 30 days.
    assert base == (Decimal("2158.26") / 30 + Decimal("2158.26") / 360) / 8
    assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
        "permit_base_pay_unknown",
        "permit_base_pay",
        CalculationStatus.PROVISIONAL,
        IssueCause.FACT,
        True,
    )


def test_hourly_marriage_prorates_the_supplement_base() -> None:
    """Half of 1680/168 is 5/hour: 7/26 of 840 is 226.15, plus 293.85 for 104h."""
    individual = Allowance(
        code="superminimo",
        description="Individual supplement",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=Decimal(168)
                ),
            )
        ),
        individual=True,
    )
    hourly = HourlyTerms(
        ccnl=load_ccnl("commercio-confcommercio"),
        chain=MonthlyPayChain(
            base=Decimal(1680),
            seniority=Decimal(0),
            allowances=((individual, Decimal(168)),),
        ),
    )
    terms = present(event_context(_req(3)).insured)
    terms = replace(terms, part_time=Decimal("0.5"), hourly_divisor=Decimal(168))
    assert hourly_marriage_pay(
        hourly, terms, terms.rates.marriage_leave, Decimal(104), date(2026, 3, 2)
    ) == (Decimal(7), Decimal("226.15"), Decimal("293.85"))


def test_hourly_marriage_names_the_missing_base() -> None:
    """An underived marriage hour identifies the leave and the missing rate."""
    terms = present(event_context(_req(3)).insured)
    day = date(2026, 3, 2)
    with pytest.raises(MissingRuleError) as error:
        hourly_marriage_pay(
            HourlyTerms(), terms, terms.rates.marriage_leave, Decimal(104), day
        )
    assert (error.value.feature, error.value.as_of) == ("disability_permits", day)
    assert error.value.remediation == (
        "Pass the hourly base of a marriage leave: the engine does not derive it here."
    )
