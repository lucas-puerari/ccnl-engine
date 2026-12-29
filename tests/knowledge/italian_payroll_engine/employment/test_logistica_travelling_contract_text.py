"""Logistica, the travelling staff on a part-time or a fixed-term contract.

Testo unico of 25 September 2025 (PDF 99d743d09249), clauses of the common
part that leave out no travelling staff:

- art. 42 c. 9 (p. 60), a change of contractor: the worker moves "mantenendo
  l'anzianità pregressa e tutti i trattamenti salariali";
- art. 55 c. 14 (p. 68): the fixed-term worker has "le ferie, la tredicesima,
  la quattordicesima mensilità, il trattamento di fine rapporto [...] in
  proporzione al periodo lavorativo prestato";
- art. 55 c. 19 (p. 69): the service at fixed term "è utile ai fini del
  computo della anzianità di servizio" of the permanent contract;
- art. 56 c. 19 (p. 71): the pay of the full time "riproporzionata in funzione
  della ridotta durata della prestazione"; c. 28 (p. 72): "I periodi di
  servizio prestati a tempo pieno vengono computati per intero";
- art. 61 c. 1 point 6 and note (p. 86): the "terzo elemento" of the workers
  with seniority up to 30 September 1981 is pay; its table is by the levels of
  the staff, 17.84 at the 3rd Super, so the caller states the amount.

Level C3, June 2026: 1,971.61 of minimo, 50.00 of EPA, 10.04 of EDR of 2021;
an increment is 24.79 every two years, up to five.  At 20 of 39 hours they are
1,011.08, 25.64 and 5.15, and the five increments of a worker hired in 2015,
123.95, are 63.56.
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
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

pytestmark = pytest.mark.census("logistica-trasporto-confetra-viaggiante")

_FULL = Decimal(39)
_FIXED = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)


def _june(
    period: EmploymentPeriod,
    *,
    service_from: date | None = None,
    hours: Decimal = _FULL,
    contract: Permanent | FixedTerm | None = None,
    elements: tuple[IndividualElement, ...] = (),
    events: tuple[OvertimeEvent, ...] = (),
) -> PeriodResult:
    first = service_from or period.started_on
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 30),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                roles=frozenset(),
                level_code="C3",
                contract_type=contract or Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(first, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(hours),
                full_time_weekly_hours=WeeklyHours(_FULL),
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _amounts(result: PeriodResult, *kinds: str) -> list[str]:
    return [str(i.amount) for i in result.pay_items if i.kind in kinds]


def _increments(result: PeriodResult) -> list[str]:
    return _amounts(result, "seniority_earning")


def test_the_part_time_pay_is_in_proportion_to_the_hours() -> None:
    """Art. 56 c. 19: 20/39 of 1,971.61, 50.00 and 10.04, 1,041.87 together."""
    result = _june(EmploymentPeriod(date(2025, 1, 1), None), hours=Decimal(20))

    assert _amounts(result, "base_salary_earning") == ["1011.08"]
    assert _amounts(result, "fixed_allowance_earning") == ["25.64", "5.15"]
    assert result.period_gross == Decimal("1041.87")


def test_the_full_time_years_count_whole_in_a_part_time() -> None:
    """Art. 56 c. 28: hired in 2015, now 20 hours: all five increments."""
    result = _june(EmploymentPeriod(date(2015, 1, 1), None), hours=Decimal(20))

    assert _increments(result) == ["63.56"]


@pytest.mark.parametrize(
    ("service_from", "increments"),
    [(date(2022, 1, 1), ["49.58"]), (None, [])],
    ids=["earlier-service", "no-earlier-service"],
)
def test_the_service_before_the_contract_counts(
    service_from: date | None, increments: list[str]
) -> None:
    """Arts. 42 c. 9 and 55 c. 19: hired in 2025, in service since 2022.

    53 months are two increments, 49.58; the 17 of the contract alone none.
    """
    period = EmploymentPeriod(date(2025, 1, 1), None)

    assert _increments(_june(period, service_from=service_from)) == increments


def test_the_fixed_term_worker_takes_the_ratei_of_the_permanent_one() -> None:
    """Art. 55 c. 14, 1 March to 30 June: four twelfths of each institute.

    Tredicesima 2,031.65 / 3 = 677.22, quattordicesima without the EDR
    2,021.61 / 3 = 673.87.  The ferie and the TFR are those of a permanent
    worker who resigns on the same day.
    """
    span = date(2026, 3, 1), date(2026, 6, 30)
    fixed = _june(EmploymentPeriod(*span), contract=_FIXED)
    permanent = _june(EmploymentPeriod(*span, TerminationCause.RESIGNATION))

    assert _amounts(fixed, "extra_month_earning") == ["677.22", "673.87"]
    for kind in ("leave_settlement_item", "tfr_accrual_item"):
        assert _amounts(fixed, kind)
        assert _amounts(fixed, kind) == _amounts(permanent, kind)


def test_the_terzo_elemento_is_pay_and_in_the_hourly_base() -> None:
    """Art. 61 c. 1: 17.84 a month, and 17.84 / 168 x 1.30 x 10 = 1.38 on overtime."""
    period = EmploymentPeriod(date(1980, 6, 1), None)
    element = (IndividualElement(code="terzo_elemento", monthly=Decimal("17.84")),)
    hours = (OvertimeEvent(date(2026, 6, 9), Decimal(10)),)
    month = _june(period, elements=element).period_gross - _june(period).period_gross
    worked = _june(period, elements=element, events=hours).period_gross
    plain = _june(period, events=hours).period_gross

    assert month == Decimal("17.84")
    assert worked - plain == Decimal("17.84") + Decimal("1.38")
