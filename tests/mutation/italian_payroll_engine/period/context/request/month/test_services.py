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

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthChange, MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentChange,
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
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)
from tests.mutation.italian_payroll_engine.compensation.duties.test_rules import (
    _request as _duties_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.agreement.services import RunContract

_ENGINE = PayrollEngine.bundled()
_WORKER = replace(
    commercio_l4(),
    ccnl_id="farmacie-municipalizzate-assofarm",
    level_code="4",
    employment_period=EmploymentPeriod(date(2023, 1, 1)),
)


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


def _gross(contract: Apprentice | Permanent, month: int = 1) -> Decimal:
    result = _ENGINE.calculate_period(
        period(replace(_WORKER, contract_type=contract), month)
    )
    return result.period_gross


def _ending(day: date) -> Apprentice:
    return Apprentice(36, training_ends_on=day, hired_on_unemployment_benefit=False)


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        # 12 of 27 days as an apprentice, 15 qualified:
        # 1,522.17 x 12/27 + 1,652.61 x 15/27 = 676.52 + 918.12.
        (date(2026, 1, 14), Decimal("1594.64")),
        # The whole month as an apprentice, the last day included.
        (date(2026, 1, 31), Decimal("1522.17")),
        # The whole month qualified, the training over the month before.
        (date(2025, 12, 31), Decimal("1652.61")),
    ],
)
def test_the_month_of_the_end_pays_each_stretch(end: date, gross: Decimal) -> None:
    """The days up to the end as an apprentice, the days after at the level."""
    assert _gross(_ending(end)) == gross


@pytest.mark.parametrize(
    ("ended", "level_attained"),
    [(date(2026, 1, 13), False), (date(2026, 1, 14), False), (date(2026, 1, 15), True)],
    ids=["before-the-end", "with-the-training", "a-day-after"],
)
def test_an_employment_that_ends_with_the_training(
    ended: date, *, level_attained: bool
) -> None:
    """No day at the level attained unless the employment goes on."""
    worker = replace(
        _WORKER,
        contract_type=_ending(date(2026, 1, 14)),
        employment_period=EmploymentPeriod(date(2023, 1, 1), ended),
    )
    result = _ENGINE.calculate_period(period(worker, 1))
    apprentice = replace(worker, contract_type=_ending(date(2026, 1, 31)))
    whole = _ENGINE.calculate_period(period(apprentice, 1))

    assert (result.period_gross > whole.period_gross) is level_attained


def test_a_month_after_the_end_is_not_split() -> None:
    """February after a January end: the qualified pay."""
    assert _gross(_ending(date(2026, 1, 14)), month=2) == _gross(Permanent(), month=2)


def test_an_end_on_the_first_day_leaves_the_first_day_as_apprentice() -> None:
    """Training over on 1 January: that day as an apprentice, the rest qualified."""
    gross = _gross(_ending(date(2026, 1, 1)))
    assert Decimal("1522.17") < gross < Decimal("1652.61")


def test_a_month_that_cannot_be_split_stays_apprentice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No daily quota to split the month by: the whole month as an apprentice."""

    def _no_quota(*_: object) -> tuple[Decimal, ...]:
        msg = "no daily quota"
        raise InvalidInputError(msg)

    monkeypatch.setattr(services, "segment_shares", _no_quota)
    assert _gross(_ending(date(2026, 1, 14))) == Decimal("1522.17")


def _january_with_hours(end: date, hours_from: date) -> Decimal:
    """Compute January in the year plan, with 20 hours from ``hours_from``.

    Returns:
        The gross of January, the training over on ``end``.
    """
    employment = replace(
        _WORKER,
        contract_type=_ending(end),
        weekly_hours=WeeklyHours(Decimal(40)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    plan = year(
        employment,
        changes=(EmploymentChange(hours_from, weekly_hours=WeeklyHours(Decimal(20))),),
    )
    first = _ENGINE.calculate_competence_year(plan).period_results[0]
    return first.period_gross


def _alone(contract: Apprentice | Permanent, hours: int) -> Decimal:
    worker = replace(
        _WORKER,
        contract_type=contract,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    return _ENGINE.calculate_period(period(worker, 1)).period_gross


@pytest.mark.parametrize(
    ("end", "hours_from", "apprentice_full", "qualified_full", "qualified_half"),
    [
        # Training over on the 14th, 20 hours from the 15th: 12 payable days
        # as a full-time apprentice, 15 qualified at half time.
        (date(2026, 1, 14), date(2026, 1, 15), 12, 0, 15),
        # Over on the 1st: one day as an apprentice, 13 qualified full time.
        (date(2026, 1, 1), date(2026, 1, 15), 1, 11, 15),
        # Hours first, training later: 1-9 apprentice full, 10-19 apprentice
        # half, then qualified at half time.
        (date(2026, 1, 19), date(2026, 1, 10), 8, 0, 11),
    ],
    ids=["14th-and-15th", "1st", "hours-before-the-end"],
)
def test_the_end_of_training_holds_when_the_hours_change(
    end: date,
    hours_from: date,
    apprentice_full: int,
    qualified_full: int,
    qualified_half: int,
) -> None:
    """Each stretch at the contract and the hours of its first day."""
    days = {
        "apprentice_full": (_alone(_ending(date(2026, 12, 31)), 40), apprentice_full),
        "apprentice_half": (
            _alone(_ending(date(2026, 12, 31)), 20),
            27 - apprentice_full - qualified_full - qualified_half,
        ),
        "qualified_full": (_alone(Permanent(), 40), qualified_full),
        "qualified_half": (_alone(Permanent(), 20), qualified_half),
    }
    expected = sum((gross * count / 27 for gross, count in days.values()), Decimal(0))
    assert abs(_january_with_hours(end, hours_from) - expected) <= Decimal("0.03")


def test_a_training_over_on_the_last_day_keeps_the_hours_split_only() -> None:
    """Over on 31 January: the whole month as an apprentice, by its hours."""
    assert abs(
        _january_with_hours(date(2026, 1, 31), date(2026, 1, 15))
        - (
            _alone(_ending(date(2026, 12, 31)), 40) * 12 / 27
            + _alone(_ending(date(2026, 12, 31)), 20) * 15 / 27
        )
    ) <= Decimal("0.03")
