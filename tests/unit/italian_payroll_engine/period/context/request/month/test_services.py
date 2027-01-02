"""A month the apprenticeship training ends inside is paid by stretches.

Assofarm level 4, hired on 1 January 2023: 1,522.17 a month as an
apprentice in its last phase, 1,652.61 at the level attained.  January 2026
has 27 payable days at the daily quota (31 less four Sundays).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthChange, MonthSegment
from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.chain.services import base_chain
from italian_payroll_engine.period.context.request.month import services
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.compensation.duties.test_rules import (
    _request as _duties_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.agreement.services import RunContract


def _date_context() -> tuple[PeriodCalculationRequest, RunContract]:
    """Build a January request and its resolved agreement.

    Returns:
        The request and resolved contract.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 1),
        payment_date=date(2026, 1, 28),
        ccnl_id="farmacie-municipalizzate-assofarm",
        level_code="4",
        opening_state=PeriodState.zero(),
        roles=frozenset(),
        contract_type=Permanent(),
        weekly_hours=WeeklyHours(Decimal(40)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employment_period=EmploymentPeriod(date(2023, 1, 16)),
    )
    return request, build_context(
        request, bundled_repository(), bundled_policies()
    ).contract


def test_inferred_end_uses_hire_and_competence_below_term() -> None:
    """A 36-month track hired 16 January ends 15 January three years later."""
    request, contract = _date_context()
    request = replace(request, contract_type=Apprentice(35, suspension_days=()))
    assert services.training_end_in_month(request, contract, RunKind.REGULAR) == date(
        2026, 1, 15
    )


@pytest.mark.parametrize(
    ("end", "employment_end", "expected"),
    [
        (date(2025, 12, 31), None, None),
        (date(2026, 1, 31), None, None),
        (date(2026, 2, 1), None, None),
        (date(2026, 1, 14), date(2026, 1, 13), None),
        (date(2026, 1, 14), date(2026, 1, 14), None),
        (date(2026, 1, 14), date(2026, 1, 15), date(2026, 1, 14)),
    ],
)
def test_training_end_requires_a_later_employed_day_in_the_month(
    end: date, employment_end: date | None, expected: date | None
) -> None:
    """Only a nonfinal training day followed by continued employment splits pay."""
    request, contract = _date_context()
    request = replace(
        request,
        contract_type=_ending(end),
        employment_period=EmploymentPeriod(date(2023, 1, 16), employment_end),
    )
    assert (
        services.training_end_in_month(request, contract, RunKind.REGULAR) == expected
    )


def test_full_time_chain_keeps_full_time_duties() -> None:
    """The level 5 minus level 6 difference is not halved in full-time pay."""
    request = _duties_request(
        HigherDuties("5", date(2026, 3, 1)),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    paid = base_chain(request, contract, request.category)[0]
    full = base_chain(request, contract, request.category, part_time=False)[0]
    result = services.month_chains(
        request, contract, request.category, (None, RunKind.REGULAR), (paid, full)
    )
    # Level 5 is 2065.18, level 6 is 1941.05: difference 124.13.
    assert sum(
        (amount for _, amount in result.full_time.allowances), Decimal()
    ) == Decimal("124.13")


def test_regular_run_reads_duties_on_last_day_not_payment_day() -> None:
    """The duties begin after the payment date but are in force on 31 March."""
    request = _duties_request(HigherDuties("5", date(2026, 3, 25)))
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    chain = base_chain(request, contract, request.category)[0]
    result = services.month_chains(
        request, contract, request.category, (None, RunKind.REGULAR), (chain, chain)
    )
    assert sum((amount for _, amount in result.month.allowances), Decimal()) == Decimal(
        "124.13"
    )


def test_segment_duties_use_each_level_and_full_time_hours() -> None:
    """The level 4 minimum less each own minimum, at full and half time."""
    half = WeeklyHours(Decimal(20))
    request = _duties_request(
        HigherDuties("4", date(2026, 3, 1)),
        level_code="5",
        weekly_hours=half,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        month_segments=(
            MonthSegment(date(2026, 3, 1), "6", half),
            MonthSegment(date(2026, 3, 18), "5", half),
        ),
    )
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    result = services.with_segments(request, contract, request.category)
    # Level 4: 2185.72; levels 6 and 5: 1941.05 and 2065.18.
    assert [
        sum((v for _, v in c.allowances), Decimal()) for c in result.full_stretches
    ] == [
        Decimal("244.67"),
        Decimal("120.54"),
    ]


def test_first_segment_duties_compare_with_its_own_level() -> None:
    """Textile level 5 minimum 2037.96 less level 3 minimum 1853.17."""
    hours = WeeklyHours(Decimal(40))
    request = _duties_request(
        HigherDuties("5", date(2026, 3, 1)),
        ccnl_id="tessile-smi",
        level_code="4",
        month_segments=(
            MonthSegment(date(2026, 3, 1), "3", hours),
            MonthSegment(date(2026, 3, 18), "4", hours),
        ),
    )
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    result = services.with_segments(request, contract, request.category)
    assert sum(
        (value for _, value in result.stretches[0][1].allowances), Decimal()
    ) == Decimal("184.79")


def _postal_request() -> tuple[PeriodCalculationRequest, RunContract]:
    """Resolve postal level 4 for an operaio with six years of seniority.

    Returns:
        The request and resolved contract.
    """
    request, _ = _date_context()
    request = replace(
        request,
        ccnl_id="servizi-postali-appalto-fise",
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact(72, date(2026, 1, 1), SenioritySource.PAYSLIP),
    )
    return request, build_context(
        request, bundled_repository(), bundled_policies()
    ).contract


def test_training_split_uses_category_for_agricultural_ladder() -> None:
    """An impiegato training for level 4 starts on the level 7 ladder."""
    request, _ = _date_context()
    request = replace(
        request,
        ccnl_id="cooperative-consorzi-agricoli",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(
            0,
            training_ends_on=date(2026, 1, 14),
            track="professionalizzante (livelli 1-5)",
        ),
    )
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    expected = contract.ccnl.level_by_code("7").base_salary.value_at(date(2026, 1, 1))
    chains = services.training_stretch(
        request, contract, WorkerCategory.IMPIEGATO, RunKind.REGULAR
    )
    assert chains is not None
    assert chains.stretches[0][1].base == expected


def test_training_net_cap_uses_clerk_age_seniority_rule() -> None:
    """The clerk under 20 has no increment in the qualified net ceiling."""
    request, _ = _date_context()
    request = replace(
        request,
        ccnl_id="comunicazione-artigianato-confartigianato",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(
            36, track="impiegati_amministrativi", training_ends_on=date(2026, 1, 14)
        ),
        seniority=SeniorityFact(
            36, date(2026, 1, 1), SenioritySource.PAYSLIP, birth_date=date(2007, 1, 1)
        ),
    )
    contract = build_context(request, bundled_repository(), bundled_policies()).contract
    assert contract.year_rules.inps is not None
    assert contract.year_rules.apprentice is not None
    # Level 4 minimum is 1763.56; gross up the ordinary net at apprentice rates.
    minimum = Decimal("1763.56")
    ordinary = contract.year_rules.inps.employee_rate
    apprentice = contract.year_rules.apprentice.employee_rate
    reduction = (minimum - minimum * (1 - ordinary) / (1 - apprentice)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    chains = services.training_stretch(
        request, contract, WorkerCategory.IMPIEGATO, RunKind.REGULAR
    )
    assert chains is not None
    assert chains.stretches[1][1].base == minimum - reduction


def test_training_qualified_stretch_retains_worker_category() -> None:
    """Postal operaio level 4 has one 44.94 seniority increment."""
    request, contract = _postal_request()
    request = replace(request, contract_type=_ending(date(2026, 1, 14)))
    chains = services.training_stretch(
        request, contract, WorkerCategory.OPERAIO, RunKind.REGULAR
    )
    assert chains is not None
    assert chains.stretches[1][1].seniority == Decimal("44.94")


def test_month_training_split_retains_worker_category() -> None:
    """The qualified postal operaio stretch keeps its 44.94 increment."""
    request, contract = _postal_request()
    request = replace(request, contract_type=_ending(date(2026, 1, 14)))
    chain = base_chain(request, contract, WorkerCategory.OPERAIO)[0]
    result = services.month_chains(
        request,
        contract,
        WorkerCategory.OPERAIO,
        (None, RunKind.REGULAR),
        (chain, chain),
    )
    assert result.stretches[1][1].seniority == Decimal("44.94")


def test_promotion_old_stretch_retains_worker_category() -> None:
    """Postal operaio level 5 has one 40.72 seniority increment."""
    request, contract = _postal_request()
    chain = base_chain(request, contract, WorkerCategory.OPERAIO)[0]
    change = MonthChange("5", Decimal("0.5"), date(2026, 1, 16))
    result = services.month_chains(
        request,
        contract,
        WorkerCategory.OPERAIO,
        (change, RunKind.REGULAR),
        (chain, chain),
    )
    assert result.stretches[0][1].seniority == Decimal("40.72")


def test_without_a_daily_quota_training_does_not_split_the_month() -> None:
    """A bundle with no monthly day-count rule keeps the training pay all month."""
    request, contract = _date_context()
    end = date(2026, 1, 15)
    request = replace(request, contract_type=_ending(end))
    contract = replace(
        contract, ccnl=contract.ccnl.model_copy(update={"work_rules": None})
    )
    assert services.training_end_in_month(request, contract, RunKind.REGULAR) == end
    assert services.training_stretch(request, contract, None, RunKind.REGULAR) is None
    chain, _ = base_chain(request, contract, None)
    month = services.month_chains(
        request, contract, None, (None, RunKind.REGULAR), (chain, chain)
    )
    assert month.stretches == ()
    assert month.month == chain


def _ending(day: date) -> Apprentice:
    return Apprentice(36, training_ends_on=day, hired_on_unemployment_benefit=False)


@pytest.mark.parametrize(
    ("last_training_day", "expected"),
    [
        (14, [(1, 40), (15, 40), (16, 20)]),
        (15, [(1, 40), (16, 20)]),
        (16, [(1, 40), (16, 20), (17, 20)]),
    ],
)
def test_training_end_inserts_one_segment_without_changing_held_hours(
    last_training_day: int, expected: list[tuple[int, int]]
) -> None:
    """D.Lgs. 81/2015 art. 42 c. 4: qualified pay starts the following day."""
    request, contract = _date_context()
    end = date(2026, 1, last_training_day)
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    request = replace(
        request,
        contract_type=_ending(end),
        weekly_hours=half,
        month_segments=(
            MonthSegment(date(2026, 1, 1), "4", full),
            MonthSegment(date(2026, 1, 16), "4", half),
        ),
    )
    result = services.with_segments(request, contract, None, end)
    assert result.segments == tuple(
        MonthSegment(date(2026, 1, day), "4", WeeklyHours(Decimal(hours)))
        for day, hours in expected
    )
    # Assofarm level 4, September 2025 table: the final segment is qualified.
    assert result.full_stretches[-1].base == Decimal("1652.61")
    assert result.stretches[-1][1].base == (Decimal("1652.61") / 2).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )


@pytest.mark.parametrize(
    ("month", "difference"), [(None, "124.13"), (2, None), (3, "124.13")]
)
def test_an_extra_month_reads_the_duties_of_the_month_of_its_pay(
    month: int | None, difference: str | None
) -> None:
    """Duties from 1 March are not in an extra month that is the February pay."""
    run = PayrollRun.thirteenth(2026, 3)
    request = replace(
        _duties_request(HigherDuties("5", date(2026, 3, 1))),
        run=run,
        payment_date=date(2026, 3, 31),
    )
    regular = replace(request, run=PayrollRun.regular(2026, 3))
    contract = build_context(regular, bundled_repository(), bundled_policies()).contract
    rules = () if month is None else (_pay_of(month),)
    parameters = contract.ccnl.parameters.model_copy(update={"extra_month_pay": rules})
    ccnl = contract.ccnl.model_copy(update={"parameters": parameters})
    chain = base_chain(request, contract, request.category)[0]

    result = services.month_chains(
        request,
        replace(contract, ccnl=ccnl),
        request.category,
        (None, RunKind.THIRTEENTH),
        (chain, chain),
    )

    paid = [amount for _, amount in result.month.allowances]
    assert sum(paid, Decimal()) == Decimal(difference or 0)


def _pay_of(month: int) -> ExtraMonthPay:
    source = RuleProvenance(status=ProvenanceStatus.ASSUMED)
    return ExtraMonthPay(kind="thirteenth", month=month, provenance=source)
