"""The fee and the waiting time a run applies to the terms of its fund.

Farmacie private art. 81: Fon.Te. past six months of service; 8.00 from the
employer and 2.00 from the worker on joining.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pension_fund.decision.services import pension_terms
from italian_payroll_engine.pension_fund.enrolment.fee.rules import EnrolmentFeeDue
from italian_payroll_engine.pension_fund.enrolment.fee.services import (
    fee_inputs,
    with_fee,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import RunKind
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.pension_fund.rules import PensionFundTerms
    from italian_payroll_engine.period.context.services import RunContext

_ENROLMENT = PensionFundEnrolment(
    "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=date(2026, 3, 1)
)


@pytest.fixture(scope="module")
def terms() -> PensionFundTerms:
    """Give the terms of a Fon.Te. member with no hiring stated.

    Returns:
        The terms before the fee of a run.
    """
    ctx = run_context("farmacie-private-h121", "4", pension_fund=_ENROLMENT)
    found = pension_terms(ctx, Decimal(0))
    assert found is not None
    return replace(found, fee=EnrolmentFeeDue(), service_unknown=False)


def _run(
    hired: date | None, kind: RunKind = RunKind.REGULAR, *, service: date | None = None
) -> RunContext:
    period = (
        None
        if hired is None
        else EmploymentPeriod(hired, uninterrupted_service_started_on=service)
    )
    run = (
        PayrollRun.thirteenth(2026, 3)
        if kind is RunKind.THIRTEENTH
        else PayrollRun.regular(2026, 3)
    )
    return run_context("farmacie-private-h121", "4", run=run, employment_period=period)


def test_before_the_minimum_service_neither_side_pays_a_rate(
    terms: PensionFundTerms,
) -> None:
    """Hired in January, March is before the sixth month."""
    found = with_fee(_run(date(2026, 1, 1)), _ENROLMENT, terms)

    assert (found.employer_rate, found.employee_rate) == (Decimal(0), Decimal(0))
    assert found.fee == EnrolmentFeeDue()


def test_a_hiring_not_stated_is_a_missing_fact_of_the_service(
    terms: PensionFundTerms,
) -> None:
    """The service is taken as completed, and flagged."""
    found = with_fee(_run(None), _ENROLMENT, terms)

    assert found.service_unknown is True
    assert found.employee_rate == terms.employee_rate > 0


def test_an_extra_month_run_charges_no_fee(terms: PensionFundTerms) -> None:
    """The month of joining charges 8.00 and 2.00 on its regular run alone."""
    hired = date(2025, 1, 1)

    assert with_fee(_run(hired), _ENROLMENT, terms).fee == EnrolmentFeeDue(
        Decimal("8.00"), Decimal("2.00")
    )
    extra = with_fee(_run(hired, RunKind.THIRTEENTH), _ENROLMENT, terms)
    assert extra == terms


@pytest.mark.parametrize(
    ("employer", "employee"),
    [(Decimal(8), Decimal(2)), (Decimal(8), Decimal(0)), (Decimal(0), Decimal(2))],
    ids=["both-sides", "employer-only", "employee-only"],
)
def test_the_fee_enters_the_inputs_of_the_decision_when_charged(
    terms: PensionFundTerms, employer: Decimal, employee: Decimal
) -> None:
    """A fee paid by either side reports both shares, including a zero share."""
    charged = replace(terms, fee=EnrolmentFeeDue(employer, employee))

    assert fee_inputs(terms) == {}
    assert fee_inputs(charged) == {
        "enrolment_fee_employer": employer,
        "enrolment_fee_employee": employee,
    }


@pytest.mark.parametrize(
    ("hired", "service", "due"),
    [
        pytest.param(date(2025, 9, 1), None, True, id="sixth-month-passed"),
        pytest.param(date(2025, 10, 1), None, False, id="one-month-short"),
        pytest.param(
            date(2025, 9, 1), date(2025, 10, 1), False, id="service-restarted"
        ),
    ],
)
def test_the_rates_start_in_the_month_the_service_is_passed(
    terms: PensionFundTerms, hired: date, service: date | None, due: bool
) -> None:
    """Six months from September are passed in March; from October in April."""
    found = with_fee(_run(hired, service=service), _ENROLMENT, terms)

    assert found.employee_rate == (terms.employee_rate if due else Decimal(0))
    assert found.employer_rate == (terms.employer_rate if due else Decimal(0))


def test_first_contribution_month_flags_an_unknown_joining_date(
    terms: PensionFundTerms,
) -> None:
    """A fee for a September hire who joined at hire would first fall in March."""
    enrolment = replace(_ENROLMENT, enrolled_on=None)
    found = with_fee(_run(date(2025, 9, 1)), enrolment, terms)

    assert found.fee == EnrolmentFeeDue(unknown=True)
