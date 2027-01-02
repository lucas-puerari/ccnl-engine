"""Seniority increments converted into Previambiente contributions.

Art. 65 lett. A) bis: the worker who opts is paid no seniority increment;
the employer pays the fund "l'importo mensile corrispondente all'aumento
periodico [...] maggiorato del 10% e riproporzionato su 12 mensilità",
Q 50,27 EUR (39.17 x 1.10 x 14 / 12 = 50.268 -> 50.27), outside the TFR.

Q in March 2026, seniority since 1 March 2022: 48 months, one increment of
36 months.  Without the option the pay holds 39.17 of increment and the
employer pays 42.24 + 22 + 5 = 69.24; with it the pay holds none and the
employer pays 69.24 + 50.27 = 119.51.  The worker pays 27.01 either way.

A worker in service since 1 March 2019 who asked on 1 March 2024 (c. 6):
60 months, one increment, stays in the pay frozen; in March 2026, 84
months, the second increment goes to the fund: 39.17 in the pay instead
of 78.34, 119.51 employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.conversion.services import (
    converted_seniority,
    kept_cycle_months,
    kept_seniority_months,
    seniority_conversion,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.legal_scenario


@pytest.mark.parametrize(
    ("since", "category", "opted", "amount", "calendar_cycle"),
    [
        (date(2011, 3, 1), WorkerCategory.QUADRO, True, "50.27", True),
        (date(2011, 3, 1), None, True, "100.54", True),
        (date(2023, 4, 1), None, True, "12.57", True),  # 9/36 of 50.27
        (date(2024, 1, 1), None, True, "0", True),
        (None, None, True, "0", True),
        (date(2011, 3, 1), None, None, "0", True),
        (date(2023, 3, 1), None, True, "50.27", False),
        (date(2023, 3, 2), None, True, "0", False),
    ],
)
def test_converted_seniority_respects_maturity_and_the_applicable_cap(
    since: date | None,
    category: WorkerCategory | None,
    opted: bool | None,
    amount: str,
    calendar_cycle: bool,
) -> None:
    """The synthetic category cap is one €50.27 increment; level Q caps at two."""
    ccnl = load_ccnl("igiene-ambientale-utilitalia")
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={
            "maximum_count": 5,
            "maximum_count_by_level": {"Q": 2},
            "maximum_count_by_category": {WorkerCategory.QUADRO: 1},
            "tiers": (),
            **(
                {}
                if calendar_cycle
                else {"january_cycle": None, "effective_from": None}
            ),
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"seniority_increments": increments}
            )
        }
    )
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employment_period=None if since is None else EmploymentPeriod(since),
            seniority=None
            if since is None
            else SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=PensionFundEnrolment(
                "PREVIAMBIENTE",
                Decimal("0.013"),
                tfr_to_fund=True,
                seniority_to_fund=opted,
            ),
        ),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=request,
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=SimpleNamespace(code="Q"),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
            worker_category=category,
        ),
    )
    if opted is None:
        assert seniority_conversion(ccnl, request) is None
    assert converted_seniority(ctx) == Decimal(amount)


def test_without_an_enrolment_there_is_no_conversion_date() -> None:
    """No pension fund enrolment means no months kept at conversion."""
    request = cast(
        "PeriodCalculationRequest", SimpleNamespace(pension_fund=NoPensionFund())
    )
    assert kept_seniority_months(request) == 0


@pytest.mark.parametrize("enrolled", [False, True])
def test_calendar_conversion_without_an_award_fact_keeps_nothing(
    enrolled: bool,
) -> None:
    """Without an applicable fund election and service fact there is no award."""
    enrolment = PensionFundEnrolment("PREVIAMBIENTE", Decimal("0.013"), True)
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            pension_fund=enrolment if enrolled else NoPensionFund(),
            seniority=None,
        ),
    )
    rules = load_ccnl("igiene-ambientale-utilitalia").parameters.seniority_increments
    assert kept_cycle_months(request, rules) == 0
