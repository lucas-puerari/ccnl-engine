"""Dates and unresolved treatment of Sunday holidays."""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import sundays, unsourced
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present


@pytest.mark.parametrize(("hired", "owed"), [(27, True), (28, True), (29, False)])
def test_anec_lists_easter_sunday_for_workers_in_service(
    hired: int, *, owed: bool
) -> None:
    """Art. 61 names Easter, 28 March 2027, including the worker hired on the day."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="esercizi-cinematografici-anec",
        level_code="3",
        period_id=PeriodId(2027, 3),
        payment_date=date(2027, 3, 27),
        employment_period=EmploymentPeriod(date(2027, 3, hired)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert sundays(ctx) == ([("easter", date(2027, 3, 28))] if owed else [])


@pytest.mark.parametrize("unpayable", [True, False])
def test_a_sourced_holiday_stays_open_if_no_divisor_applies(*, unpayable: bool) -> None:
    """Even the statutory 25 April entitlement is unresolved without a daily divisor."""
    clause = present(load_ccnl("commercio-confcommercio").work_rules).sunday_holidays
    assert clause is not None

    assert (
        unsourced(clause, [("04-25", date(2027, 4, 25))], unpayable=unpayable)
        is unpayable
    )
