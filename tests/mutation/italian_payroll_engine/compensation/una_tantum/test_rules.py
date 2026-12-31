"""The una tantum model and the arrears its installments become."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.models import (
    UnaTantum,
    UnaTantumInstallment,
)
from italian_payroll_engine.compensation.una_tantum.rules import (
    _months,
    una_tantum_events,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FIAIP = load_ccnl("agenti-immobiliari-fiaip")


def _request(hired: date) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2025, month=9),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2025, 9, 27),
            level_code="IV",
            employment_period=EmploymentPeriod(hired),
            weekly_hours=None,
            full_time_weekly_hours=None,
            prior_year=PriorYearTaxFacts(),
        ),
    )


def test_a_hire_of_the_year_of_payment_is_taxed_with_the_run() -> None:
    """Hired 1 January 2025: 4 of 16 months, all of 2025, 25.00 ordinary."""
    events, _ = una_tantum_events(_request(date(2025, 1, 1)), _FIAIP, RunKind.REGULAR)
    assert [(e.reference_period, e.amount) for e in events] == [
        (PeriodId(2025, 4), Decimal("25.00"))
    ]


def test_an_una_tantum_is_out_of_the_tfr_base() -> None:
    """Hired in 2023: 12 of 16 months of 2024, 4 of 2025; art. 178 leaves both out."""
    events, _ = una_tantum_events(_request(date(2023, 1, 1)), _FIAIP, RunKind.REGULAR)
    assert [(e.reference_period, e.amount, e.in_tfr_base) for e in events] == [
        (PeriodId(2024, 12), Decimal("75.00"), False),
        (PeriodId(2025, 4), Decimal("25.00"), False),
    ]


def test_less_than_half_a_covered_month_is_no_month() -> None:
    """Hired 20 April 2025: 11 days of April, no month served, nothing paid."""
    events, met = una_tantum_events(
        _request(date(2025, 4, 20)), _FIAIP, RunKind.REGULAR
    )
    assert (events, met) == ((), _FIAIP.parameters.una_tantum)


def test_fifteen_days_of_a_month_make_a_month() -> None:
    """Hired 16 April 2025: 15 days of April make one month, 6.25."""
    events, _ = una_tantum_events(_request(date(2025, 4, 16)), _FIAIP, RunKind.REGULAR)
    assert [e.amount for e in events] == [Decimal("6.25")]


_PROVENANCE = _FIAIP.parameters.una_tantum[0].provenance


def _una(**fields: Any) -> UnaTantum:  # noqa: ANN401
    values: dict[str, Any] = {
        "code": "UT",
        "covers_from": date(2024, 1, 1),
        "covers_until": date(2024, 12, 31),
        "installments": (
            UnaTantumInstallment(paid_in=date(2025, 3, 1), amounts={"A": Decimal(1)}),
        ),
        "provenance": _PROVENANCE,
        "readings": _FIAIP.parameters.una_tantum[0].readings,
        **fields,
    }
    return UnaTantum(**values)


@pytest.mark.parametrize(
    ("paid_in", "amounts", "message"),
    [
        (date(2025, 3, 2), {"A": Decimal(1)}, "first day"),
        (date(2025, 3, 1), {}, "one table"),
        (date(2025, 3, 1), {"A": Decimal(0)}, "above zero"),
    ],
)
def test_an_installment_is_a_month_and_its_amounts(
    paid_in: date, amounts: dict[str, Decimal], message: str
) -> None:
    """Paid in a month; an amount above zero per level."""
    with pytest.raises(ValidationError, match=message):
        UnaTantumInstallment(paid_in=paid_in, amounts=amounts)


def test_the_vacancy_runs_forward() -> None:
    """Its last day follows its first."""
    with pytest.raises(ValidationError, match="precedes"):
        _una(covers_until=date(2023, 12, 31))


@pytest.mark.parametrize(
    "days",
    [
        (date(2025, 5, 1), date(2025, 3, 1)),
        (date(2025, 3, 1), date(2025, 3, 1)),
        (date(2024, 1, 1),),
    ],
)
def test_installments_follow_the_vacancy_in_order(days: tuple[date, ...]) -> None:
    """Out of order, twice in a month, or on the first day of the vacancy."""
    installments = tuple(
        UnaTantumInstallment(paid_in=d, amounts={"A": Decimal(1)}) for d in days
    )
    with pytest.raises(ValidationError, match="in order"):
        _una(installments=installments)


def test_a_valid_una_tantum_loads() -> None:
    """The default fields make a valid una tantum."""
    assert _una().code == "UT"


def _may_2026(
    hired: date, weekly: int | None = None, full: int | None = None
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2026, month=5),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2026, 5, 27),
            level_code="IV",
            employment_period=EmploymentPeriod(hired),
            weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
            full_time_weekly_hours=None if full is None else WeeklyHours(Decimal(full)),
            prior_year=PriorYearTaxFacts(),
        ),
    )


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        # 16 October 2024: October has 16 days, every month to April counts.
        (date(2024, 10, 16), "43.75"),
        # 18 October: 14 days of October, six months.
        (date(2024, 10, 18), "37.50"),
    ],
)
def test_the_second_installment_counts_the_months_from_the_hire(
    hired: date, amount: str
) -> None:
    """May 2026 pays the installment of May, after skipping September's."""
    events, _ = una_tantum_events(_may_2026(hired), _FIAIP, RunKind.REGULAR)
    assert [(e.amount, e.event_date) for e in events] == [
        (Decimal(amount), date(2026, 5, 1))
    ]


@pytest.mark.parametrize(("weekly", "full"), [(20, None), (None, 40), (40, 40)])
def test_hours_stated_in_part_are_a_full_time(
    weekly: int | None, full: int | None
) -> None:
    """Weekly or full-time hours alone, or equal, pay the whole."""
    events, _ = una_tantum_events(
        _may_2026(date(2023, 1, 1), weekly, full), _FIAIP, RunKind.REGULAR
    )
    assert [e.amount for e in events] == [Decimal("100.00")]


@pytest.mark.parametrize(
    ("first", "last", "months"),
    [
        (date(2024, 1, 1), date(2024, 3, 10), [(2024, 1), (2024, 2)]),
        (date(2024, 1, 1), date(2024, 3, 15), [(2024, 1), (2024, 2), (2024, 3)]),
        (date(2024, 1, 17), date(2024, 2, 29), [(2024, 1), (2024, 2)]),
        (date(2024, 1, 18), date(2024, 2, 29), [(2024, 2)]),
    ],
)
def test_a_month_counts_from_its_fifteenth_day(
    first: date, last: date, months: list[tuple[int, int]]
) -> None:
    """15 days of a first or last month make a month, 14 do not."""
    assert _months(first, last) == months


_ANAV = load_ccnl("noleggio-autobus-conducente-anav")


def _january_2026(hired: date) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2026, month=1),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2026, 1, 27),
            level_code="C2",
            employment_period=EmploymentPeriod(hired),
            weekly_hours=None,
            full_time_weekly_hours=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=Decimal(0),
        ),
    )


@pytest.mark.census("noleggio-autobus-conducente-anav")
@pytest.mark.parametrize(
    ("hired", "amounts"),
    [
        # Renewal of 23 May 2025: 300.00 at C2 for January 2024 - May 2025.
        (date(2023, 1, 1), ["300.00"]),
        # 16 days of March 2024 are "superiore ai 15 giorni": 15 of 17 months.
        (date(2024, 3, 16), ["264.71"]),
        # 15 days are not: 14 of 17 months.
        (date(2024, 3, 17), ["247.06"]),
        # Not in service on 23 May 2025, the signing.
        (date(2025, 5, 26), []),
    ],
)
def test_anav_pays_the_months_above_fifteen_days_to_the_staff_in_service(
    hired: date, amounts: list[str]
) -> None:
    """The second installment, January 2026, all of earlier years."""
    events, _ = una_tantum_events(_january_2026(hired), _ANAV, RunKind.REGULAR)
    assert [str(e.amount) for e in events] == amounts
    assert all(e.reference_period == PeriodId(2025, 5) for e in events)


@pytest.mark.parametrize(
    ("agreement", "period_request", "expected"),
    [
        (_FIAIP, _request(date(2023, 12, 31)), Decimal("100.00")),
        (_FIAIP, _request(date(2025, 5, 2)), Decimal("0.00")),
        (_ANAV, _january_2026(date(2023, 12, 31)), Decimal("300.00")),
        (_ANAV, _january_2026(date(2025, 5, 24)), Decimal("0.00")),
    ],
)
def test_renewal_payment_month_requires_an_eligible_hire(
    agreement: CCNL,
    period_request: PeriodCalculationRequest,
    expected: Decimal,
) -> None:
    """IV: 100 x 16/16 = 100 in September; C2: 600/2 x 17/17 = 300 in January.

    Hiring 2 May 2025 is after the FIAIP covered period; hiring 24 May
    2025 misses the ANAV signature date. Both receive zero.
    """
    events, met = una_tantum_events(period_request, agreement, RunKind.REGULAR)
    assert met
    assert sum((event.amount for event in events), Decimal(0)) == expected


def test_an_employment_ended_before_the_signing_is_owed_nothing() -> None:
    """In service until 30 April 2025: not in force on 23 May 2025."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_january_2026(date(2023, 1, 1))),
            "employment_period": EmploymentPeriod(date(2023, 1, 1), date(2025, 4, 30)),
        }),
    )
    assert una_tantum_events(request, _ANAV, RunKind.REGULAR) == (
        (),
        _ANAV.parameters.una_tantum,
    )


def test_a_fixed_term_ended_within_the_period_counts_its_months() -> None:
    """FIAIP has no service day: in service to 31 October 2024, 10 of 16."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_may_2026(date(2024, 1, 1))),
            "employment_period": EmploymentPeriod(date(2024, 1, 1), date(2024, 10, 31)),
        }),
    )
    events, _ = una_tantum_events(request, _FIAIP, RunKind.REGULAR)
    assert [e.amount for e in events] == [Decimal("62.50")]


def test_an_employment_ended_on_the_signing_day_is_in_service() -> None:
    """In force on 23 May 2025, its last day: 23 days of May count, 17 of 17."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_january_2026(date(2023, 1, 1))),
            "employment_period": EmploymentPeriod(date(2023, 1, 1), date(2025, 5, 23)),
        }),
    )
    events, _ = una_tantum_events(request, _ANAV, RunKind.REGULAR)
    assert [e.amount for e in events] == [Decimal("300.00")]


def test_the_earlier_years_carry_the_declared_unused_deductions() -> None:
    """Art. 21 c. 4 TUIR: the worker's declaration reaches the separate share only."""
    declared = PriorYearTaxFacts(arrears_unused_deductions=Decimal("40.00"))
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_may_2026(date(2024, 1, 1))),
            "prior_year": declared,
        }),
    )
    events, _ = una_tantum_events(request, _FIAIP, RunKind.REGULAR)

    assert [(e.reference_period, e.unused_deductions) for e in events] == [
        (PeriodId(2025, 4), Decimal("40.00")),
    ]


@pytest.mark.parametrize(
    "condition",
    [
        {"period_reductions": True},
        {"permanent_only": True},
        {"in_service_on": date(2025, 1, 1)},
        {"hired_by_day": 15},
        {"accrual_denominator": 12},
    ],
    ids=lambda c: next(iter(c)),
)
def test_a_whole_una_tantum_has_no_other_condition(condition: dict[str, Any]) -> None:
    """Nothing it would leave out in silence."""
    assert _una(whole_in_service=True).whole_in_service is True
    with pytest.raises(ValidationError, match="takes no other condition"):
        _una(whole_in_service=True, **condition)


def test_a_whole_una_tantum_needs_the_employment_period() -> None:
    """Autoscuole, January 2027: nothing without it, the clause still met."""
    ccnl = load_ccnl("autoscuole-unasca")
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2027, month=1),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            level_code="4",
            contract_type=None,
            employment_period=None,
        ),
    )

    events, met = una_tantum_events(request, ccnl, RunKind.REGULAR)

    assert (events, met) == ((), ccnl.parameters.una_tantum)


def test_a_whole_una_tantum_paid_within_its_period_ends_with_the_service() -> None:
    """Left on 20 October 2024: the last month served is October, 1.00 whole."""
    una = _una(
        whole_in_service=True,
        installments=(
            UnaTantumInstallment(paid_in=date(2024, 10, 1), amounts={"A": Decimal(1)}),
        ),
    )
    parameters = _FIAIP.parameters.model_copy(update={"una_tantum": (una,)})
    ccnl = _FIAIP.model_copy(update={"parameters": parameters})
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2024, month=10),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2024, 10, 27),
            level_code="A",
            employment_period=EmploymentPeriod(date(2024, 9, 1), date(2024, 10, 20)),
            weekly_hours=None,
            full_time_weekly_hours=None,
            prior_year=PriorYearTaxFacts(),
        ),
    )

    events, _ = una_tantum_events(request, ccnl, RunKind.REGULAR)

    assert [(e.reference_period, e.amount) for e in events] == [
        (PeriodId(2024, 10), Decimal("1.00"))
    ]


def _crafted(
    period: EmploymentPeriod,
    subsector: str | None = None,
    *,
    roles: frozenset[str] | None = None,
    required_role: str | None = None,
    **fields: Any,  # noqa: ANN401
) -> list[Decimal]:
    """Return what an una tantum of 12.00 for the year 2024 pays in March 2025.

    Returns:
        The amounts of the arrears events.
    """
    installment = UnaTantumInstallment(
        paid_in=date(2025, 3, 1),
        amounts={"A": Decimal(12)},
        required_role=required_role,
    )
    una = _una(installments=(installment,), **fields)
    parameters = _FIAIP.parameters.model_copy(update={"una_tantum": (una,)})
    request = SimpleNamespace(
        period_id=PeriodId(year=2025, month=3),
        employer=SimpleNamespace(subsector=subsector),
        roles=roles,
        una_tantum_advance=None,
        payment_date=date(2025, 3, 27),
        level_code="A",
        employment_period=period,
        weekly_hours=None,
        full_time_weekly_hours=None,
        prior_year=PriorYearTaxFacts(),
    )
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", request),
        _FIAIP.model_copy(update={"parameters": parameters}),
        RunKind.REGULAR,
    )
    return [e.amount for e in events]


def test_a_hire_on_the_last_day_covered_is_within_the_period() -> None:
    """One day makes the month where the clause asks for one: 12.00 / 12."""
    hired = EmploymentPeriod(date(2024, 12, 31))
    assert _crafted(hired, month_min_days=1) == [Decimal("1.00")]
    assert _crafted(hired) == []


def test_a_hire_on_the_service_day_is_in_service() -> None:
    """Hired on 1 December, the day the clause asks for: one month."""
    hired = EmploymentPeriod(date(2024, 12, 1))
    assert _crafted(hired, in_service_on=date(2024, 12, 1)) == [Decimal("1.00")]


def test_the_months_covered_count_by_the_days_of_the_clause() -> None:
    """From 16 January, 16 days, where a month takes 17: 11 of 11 months."""
    paid = _crafted(
        EmploymentPeriod(date(2023, 1, 1)),
        covers_from=date(2024, 1, 16),
        month_min_days=17,
    )
    assert paid == [Decimal("12.00")]


def test_a_clause_on_the_day_of_the_hire_counts_the_month_of_the_exit() -> None:
    """Left on 1 June: January to June, 6 of 12 months."""
    period = EmploymentPeriod(date(2024, 1, 1), date(2024, 6, 1))
    assert _crafted(period, hired_by_day=15) == [Decimal("6.00")]


@pytest.mark.parametrize(
    ("hired", "weekly", "reference", "amount"),
    [
        (date(2020, 1, 1), 40, PeriodId(2026, 10), "500.00"),
        (date(2020, 1, 1), 20, PeriodId(2026, 10), "250.00"),
        (date(2026, 11, 10), 40, PeriodId(2027, 1), "500.00"),
    ],
    ids=["full-time", "half-time", "after-the-vacancy"],
)
def test_a_whole_una_tantum_follows_the_hours_and_the_months_served(
    hired: date, weekly: int, reference: PeriodId, amount: str
) -> None:
    """Autoscuole level 4, January 2027: 500.00, half of it on 20 hours of 40."""
    request = SimpleNamespace(
        period_id=PeriodId(year=2027, month=1),
        employer=SimpleNamespace(subsector=None),
        una_tantum_advance=None,
        payment_date=date(2027, 1, 27),
        level_code="4",
        contract_type=None,
        employment_period=EmploymentPeriod(hired),
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        prior_year=PriorYearTaxFacts(),
    )
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", request),
        load_ccnl("autoscuole-unasca"),
        RunKind.REGULAR,
    )
    assert [(e.reference_period, e.amount) for e in events] == [
        (reference, Decimal(amount))
    ]


@pytest.mark.parametrize(
    ("fields", "subsector", "paid"),
    [
        ({}, None, True),
        ({}, "travel", True),
        ({"subsectors": ("travel",)}, "travel", True),
        ({"subsectors": ("travel",)}, "hotels", False),
        ({"subsectors": ("travel",)}, None, False),
        ({"excluded_subsectors": ("travel",)}, "travel", False),
        ({"excluded_subsectors": ("travel",)}, "hotels", True),
        ({"excluded_subsectors": ("travel",)}, None, True),
    ],
)
def test_an_una_tantum_of_some_sub_sectors(
    fields: dict[str, tuple[str, ...]],
    subsector: str | None,
    paid: bool,
) -> None:
    """Paid by the sub-sectors it names, or by every one it does not exclude."""
    period = EmploymentPeriod(date(2023, 1, 1))

    amounts = _crafted(
        period,
        subsector,
        subsectors=fields.get("subsectors", ()),
        excluded_subsectors=fields.get("excluded_subsectors", ()),
    )

    assert amounts == ([Decimal("12.00")] if paid else [])


@pytest.mark.parametrize(
    ("roles", "paid"),
    [(None, False), (frozenset({"other"}), False), (frozenset({"eligible"}), True)],
)
def test_only_the_named_role_receives_the_installment(
    roles: frozenset[str] | None, *, paid: bool
) -> None:
    """The eligible role earns all twelve months at one euro per month."""
    period = EmploymentPeriod(date(2024, 1, 1))
    assert _crafted(period, roles=roles, required_role="eligible") == (
        [Decimal("12.00")] if paid else []
    )


def test_the_sub_sectors_are_named_or_excluded() -> None:
    """Not both: the two lists would contradict each other."""
    with pytest.raises(ValidationError, match="not both"):
        _una(subsectors=("a",), excluded_subsectors=("b",))
