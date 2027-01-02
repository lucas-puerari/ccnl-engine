"""Relative absorption of individual pay against a reference level."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.step.rules import (
    _pay_dates,
    _payable_span,
    _relative_steps,
    paid_step_increase,
    relative_reduction,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EarnedIncrements,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    SeniorityPromotion,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.cadence.models import CadenceChange
from italian_payroll_engine.seniority.definitions.models import SeniorityTier
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.models import StepStart

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.step.models import (
        RelativeAbsorption,
    )

_RULES = "italian_payroll_engine.compensation.individual.step.rules."


@pytest.mark.parametrize(
    ("month", "months", "expected"),
    [(2, None, "0"), (3, None, "2.07"), (3, 0, "2.07"), (3, 48, "55.83")],
)
def test_relative_reduction_uses_minimum_and_bare_step_differences(
    month: int, months: int | None, expected: str
) -> None:
    """The level minima differ by EUR 2.07 more and a new bare step by 53.76."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    day = date(2026, month, 1)
    fact = (
        None if months is None else SeniorityFact(months, day, SenioritySource.PAYSLIP)
    )
    assert relative_reduction(ccnl, clause, fact, date(2026, 2, 1), day) == Decimal(
        expected
    )


def test_an_unchanged_difference_absorbs_nothing() -> None:
    """Between two months of the same table the minima differ by as much."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    march, april = date(2026, 3, 1), date(2026, 4, 1)
    assert relative_reduction(ccnl, clause, None, march, april) == 0


@pytest.mark.parametrize(
    ("months", "on", "adjustment", "counted"),
    [
        # 48 months reached on 2 March: 47 on the first of it, 46 in February.
        (48, date(2026, 3, 2), None, [46, 47]),
        (48, date(2026, 3, 2), -6, [40, 41]),
        (48, date(2026, 3, 2), 3, [49, 50]),
        # The service recognised starts on 20 March, and never falls under 0.
        (0, date(2026, 3, 20), None, [0, 0]),
        (1, date(2026, 3, 1), -6, [0, 0]),
    ],
    ids=["first-of-month", "delayed", "advanced", "not-started", "never-negative"],
)
def test_the_steps_count_the_service_at_the_first_of_each_month(
    monkeypatch: pytest.MonkeyPatch,
    months: int,
    on: date,
    adjustment: int | None,
    counted: list[int],
) -> None:
    """Three steps held before and five after are two new ones, 10 euro each."""
    asked: list[tuple[object, ...]] = []
    steps = iter((3, 5))

    def count(
        *args: object,
        worker_category: WorkerCategory | None,
        months_at_change: int | None,
    ) -> int:
        assert months_at_change is None
        asked.append((*args, worker_category))
        return next(steps)

    monkeypatch.setattr(_RULES + "_resolve_seniority_count", count)
    ccnl = load_ccnl("commercio-confcommercio")
    rule = SimpleNamespace(level="QD3", bare_step_difference=Decimal(10))
    fact = SeniorityFact(
        months, on, SenioritySource.PAYSLIP, step_months_adjustment=adjustment
    )
    value = _relative_steps(
        ccnl,
        cast("RelativeAbsorption", rule),
        fact,
        date(2026, 2, 15),
        date(2026, 3, 31),
    )
    assert value == Decimal(20)
    assert asked == [
        (ccnl.parameters.seniority_increments, "QD3", None, service, None)
        for service in counted
    ]


@pytest.mark.parametrize(
    ("count", "relative", "whole"),
    [
        (None, "53.76", "109.61"),
        (0, "53.76", "109.61"),
        (6, "53.76", "109.61"),
        (7, "0", "0"),
    ],
)
def test_absorption_uses_only_steps_paid_by_the_selected_clock(
    count: int | None,
    relative: str,
    whole: str,
) -> None:
    """The restart matures in March with or without a stated award."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    hired = date(2020, 1, 1)
    feb, mar = date(2026, 2, 1), date(2026, 3, 1)
    fact = SeniorityFact(
        73,
        feb,
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"),
    )
    if count is not None:
        fact = replace(fact, earned=EarnedIncrements(count, Decimal("109.61") * count))
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            seniority=fact,
            employment_period=EmploymentPeriod(hired),
            contract_type=Permanent(),
            pension_fund=None,
            roles=frozenset(),
        ),
    )
    assert _relative_steps(ccnl, clause, fact, feb, mar, request=request) == Decimal(
        relative
    )
    assert paid_step_increase(
        ccnl, "QD3", fact, feb, mar, request=request, category=None
    ) == Decimal(whole)
    assert (
        paid_step_increase(ccnl, "QD3", fact, mar, mar, request=request, category=None)
        == 0
    )


@pytest.mark.parametrize(("count", "whole"), [(6, "109.61"), (7, "0")])
def test_stated_award_respects_the_cap_when_service_matures_a_step(
    count: int, whole: str
) -> None:
    """The regular service clock matures in March, but cannot pay an eighth step."""
    ccnl = load_ccnl("bancari-abi")
    feb, mar = date(2026, 2, 1), date(2026, 3, 1)
    fact = SeniorityFact(
        47,
        feb,
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(count, Decimal("109.61") * count),
    )
    assert paid_step_increase(
        ccnl, "QD3", fact, feb, mar, request=None, category=None
    ) == Decimal(whole)


@pytest.mark.parametrize(
    ("adjustment", "stated", "early", "late"),
    [
        (12, 0, date(2028, 8, 1), date(2028, 9, 1)),
        (-12, 1, date(2027, 8, 1), date(2027, 9, 1)),
    ],
)
@pytest.mark.parametrize("with_request", [False, True])
def test_adjustment_already_in_force_belongs_to_the_award(
    adjustment: int,
    stated: int,
    early: date,
    late: date,
    *,
    with_request: bool,
) -> None:
    """40 ± 12 in January is 52 or 28; the next threshold is 84 or 48."""
    fact = _fact(
        40,
        date(2026, 1, 31),
        step_months_adjustment=adjustment,
        earned=EarnedIncrements(stated, stated * Decimal("49.54")),
    )
    ccnl = load_ccnl("bancari-abi")
    request = _request(fact) if with_request else None
    assert _payable_span(ccnl, "3A1", fact, early, request, None) == (1 - stated, 0)
    assert _payable_span(ccnl, "3A1", fact, late, request, None) == (1 - stated, 1)
    assert paid_step_increase(
        ccnl, "3A1", fact, early, late, request=request, category=None
    ) == Decimal("49.54")


@pytest.mark.parametrize("earned", [None, EarnedIncrements(0, Decimal(0))])
def test_standalone_next_month_still_counts_the_previous_month(
    earned: EarnedIncrements | None,
) -> None:
    """A 15 March anniversary waits until April, with or without a stated award."""
    fact = _fact(47, date(2026, 2, 15), earned=earned)
    ccnl = _abi(step_start=StepStart())
    assert _payable_span(ccnl, "3A1", fact, _MAR, None, None) == (0, 0)
    assert _payable_span(ccnl, "3A1", fact, date(2026, 4, 1), None, None) == (0, 1)


def test_a_renewal_cannot_revalue_an_already_absorbed_step() -> None:
    """The first step was paid at 49.54, even though its rate is now 60."""
    ccnl = load_ccnl("bancari-abi")
    feb, mar, apr = (date(2026, m, 1) for m in (2, 3, 4))
    series = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=feb, valid_until=apr, value=Decimal("49.54")),
            ValidityPeriod(valid_from=apr, valid_until=None, value=Decimal(60)),
        )
    )
    rules = ccnl.parameters.seniority_increments.model_copy(
        update={
            "amount_by_level": {"3A4": series},
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={
                    "seniority_increments": rules,
                }
            )
        }
    )
    fact = SeniorityFact(48, mar, SenioritySource.PAYSLIP)
    assert paid_step_increase(
        ccnl, "3A4", fact, feb, apr, request=None, category=None
    ) == Decimal("49.54")


_FEB = date(2026, 2, 1)
_MAR = date(2026, 3, 1)


def _abi(**increments: object) -> "CCNL":
    """Return the ABI agreement with the given increment rules replaced.

    Returns:
        The agreement; its first step is due after 48 months, then every 36.
    """
    ccnl = load_ccnl("bancari-abi")
    rules = ccnl.parameters.seniority_increments.model_copy(update=increments)
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": rules})
    return ccnl.model_copy(update={"parameters": parameters})


def _series(amount: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2000, 1, 1), valid_until=None, value=Decimal(amount)
            ),
        )
    )


def _request(
    fact: SeniorityFact,
    contract: Permanent | FixedTerm | Apprentice | None = None,
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="bancari-abi",
        level_code="3A4",
        employment_period=EmploymentPeriod(date(2018, 1, 1)),
        seniority=fact,
        contract_type=Permanent() if contract is None else contract,
    )


def _fact(
    months: int,
    as_of: date = _FEB,
    *,
    earned: EarnedIncrements | None = None,
    promotion: SeniorityPromotion | None = None,
    step_months_adjustment: int | None = None,
) -> SeniorityFact:
    return SeniorityFact(
        months,
        as_of,
        SenioritySource.PAYSLIP,
        earned=earned,
        promotion=promotion,
        step_months_adjustment=step_months_adjustment,
    )


@pytest.mark.parametrize(
    ("contract", "permanent_only", "span"),
    [
        (Permanent(), True, (0, 1)),
        (FixedTerm(), False, (0, 1)),
        (FixedTerm(), True, (0, 0)),
        (Apprentice(12), False, (0, 0)),
    ],
    ids=["permanent", "term-paid", "term-excluded", "apprentice"],
)
def test_no_step_is_payable_to_apprentices_or_excluded_terms(
    contract: Permanent | FixedTerm | Apprentice,
    *,
    permanent_only: bool,
    span: tuple[int, int],
) -> None:
    """The 48th month in March pays one step, unless the contract excludes it."""
    ccnl = _abi(permanent_only=permanent_only)
    fact = _fact(47)
    assert (
        _payable_span(ccnl, "3A4", fact, _MAR, _request(fact, contract), None) == span
    )


def test_nothing_is_payable_before_the_recognised_service_starts() -> None:
    """A service recognised from March has no step on the February pay date."""
    fact = SeniorityFact.since(_MAR, SenioritySource.EMPLOYER_RECORDS)
    assert _payable_span(_abi(), "3A4", fact, _FEB, _request(fact), None) == (0, 0)


@pytest.mark.parametrize(
    ("adjustment", "on", "span"),
    [(None, _MAR, (0, 1)), (-6, _MAR, (0, 0)), (1, _FEB, (0, 1))],
    ids=["ordinary", "delayed", "advanced"],
)
def test_the_request_clock_carries_the_step_adjustment(
    adjustment: int | None, on: date, span: tuple[int, int]
) -> None:
    """With 47 months in February, one month either way moves the first step."""
    fact = _fact(47, step_months_adjustment=adjustment)
    assert _payable_span(_abi(), "3A4", fact, on, _request(fact), None) == span


@pytest.mark.parametrize(
    ("months", "with_request", "span"),
    [(47, True, (0, 1)), (47, False, (0, 1)), (48, True, (1, 0))],
)
def test_a_stated_award_counts_only_the_steps_matured_after_it(
    months: int, *, with_request: bool, span: tuple[int, int]
) -> None:
    """A step already matured on the fact date is part of the stated award."""
    fact = _fact(months, earned=EarnedIncrements(3, Decimal(150)))
    request = _request(fact) if with_request else None
    assert _payable_span(_abi(), "3A4", fact, _MAR, request, None) == span


@pytest.mark.parametrize(
    ("stated", "with_request"),
    [(True, True), (True, False), (False, True), (False, False)],
)
def test_the_category_maximum_limits_the_payable_steps(
    *, stated: bool, with_request: bool
) -> None:
    """A category with no increment earns none on either clock."""
    ccnl = _abi(maximum_count_by_category={WorkerCategory.OPERAIO: 0})
    earned = EarnedIncrements(0, Decimal(0)) if stated else None
    fact = _fact(47, earned=earned)
    request = _request(fact) if with_request else None
    assert _payable_span(ccnl, "3A4", fact, _MAR, request, None) == (0, 1)
    assert _payable_span(ccnl, "3A4", fact, _MAR, request, WorkerCategory.OPERAIO) == (
        0,
        0,
    )


@pytest.mark.parametrize(
    ("earned", "on", "span"),
    [
        (None, date(2026, 1, 1), (0, 3)),
        (EarnedIncrements(1, Decimal(50)), date(2029, 1, 1), (3, 1)),
    ],
    ids=["whole-clock", "stated-award"],
)
def test_the_request_clock_counts_across_a_cadence_change(
    earned: EarnedIncrements | None, on: date, span: tuple[int, int]
) -> None:
    """Service from 2018: the step under way in 2019 keeps 24 months, then 36."""
    provenance = load_ccnl("bancari-abi").parameters.seniority_increments.provenance
    assert provenance is not None
    change = CadenceChange(
        previous_cadence_months=24,
        changed_on=date(2020, 1, 1),
        provenance=provenance,
    )
    fact = _fact(96, date(2026, 1, 1), earned=earned)
    ccnl = _abi(cadence_change=change, freezes=())
    assert _payable_span(ccnl, "3A4", fact, on, _request(fact), None) == span


def test_two_steps_are_priced_at_the_month_each_is_first_paid() -> None:
    """49.54 in March 2026 and 60.00 in March 2029: the table moved in between."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2023, 7, 1),
                valid_until=date(2027, 1, 1),
                value=Decimal("49.54"),
            ),
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(60)
            ),
        )
    )
    ccnl = _abi(amount_by_level={"3A4": series})
    assert paid_step_increase(
        ccnl, "3A4", _fact(47), _FEB, date(2029, 4, 1), request=None, category=None
    ) == Decimal("109.54")


@pytest.mark.parametrize("with_request", [True, False])
def test_steps_are_priced_on_their_own_slot_of_the_schedule(
    *, with_request: bool
) -> None:
    """One 10-euro step is in the award; the next two slots are worth 100 each."""
    tiers = (
        SeniorityTier(
            cadence_months=36, maximum_count=1, amount_by_level={"3A4": _series("10")}
        ),
        SeniorityTier(
            cadence_months=36, maximum_count=5, amount_by_level={"3A4": _series("100")}
        ),
    )
    ccnl = _abi(tiers=tiers, amount_by_level={}, freezes=())
    fact = _fact(36, earned=EarnedIncrements(1, Decimal(10)))
    assert paid_step_increase(
        ccnl,
        "3A4",
        fact,
        _FEB,
        date(2032, 3, 1),
        request=_request(fact) if with_request else None,
        category=None,
    ) == Decimal(200)


def test_the_paid_step_uses_the_category_rate_and_maximum() -> None:
    """The category step is 30.00; a category with no steps absorbs nothing."""
    priced = _abi(
        amount_by_level_by_category={WorkerCategory.OPERAIO: {"3A4": _series("30")}}
    )
    none_paid = _abi(maximum_count_by_category={WorkerCategory.OPERAIO: 0})
    fact = _fact(47)
    for ccnl, expected in ((priced, Decimal(30)), (none_paid, Decimal(0))):
        assert (
            paid_step_increase(
                ccnl,
                "3A4",
                fact,
                _FEB,
                _MAR,
                request=_request(fact),
                category=WorkerCategory.OPERAIO,
            )
            == expected
        )


@pytest.mark.parametrize(
    ("category", "expected"), [(None, "55.83"), (WorkerCategory.OPERAIO, "2.07")]
)
def test_relative_reduction_reads_the_request_clock_and_category(
    category: WorkerCategory | None, expected: str
) -> None:
    """The restarted clock matures a 53.76 step that the service alone misses."""
    ccnl = _abi(maximum_count_by_category={WorkerCategory.OPERAIO: 0})
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    fact = _fact(73, promotion=SeniorityPromotion(date(2022, 3, 15), "QD2"))
    assert relative_reduction(
        ccnl, clause, fact, _FEB, _MAR, request=_request(fact), category=category
    ) == Decimal(expected)


@pytest.mark.parametrize(
    ("granted", "day", "dates"),
    [
        (date(2026, 1, 15), date(2026, 3, 20), [_FEB, date(2026, 3, 20)]),
        (date(2025, 11, 30), _FEB, [date(2025, 12, 1), date(2026, 1, 1), _FEB]),
        (_FEB, date(2026, 2, 20), [date(2026, 2, 20)]),
    ],
    ids=["mid-month", "across-the-year", "same-month"],
)
def test_the_step_pay_dates_are_the_first_of_each_month_then_the_run(
    granted: date, day: date, dates: list[date]
) -> None:
    """The month of the stated balance is not a new pay date."""
    assert list(_pay_dates(granted, day)) == dates


def test_the_walk_prices_a_step_on_the_run_but_not_before_it() -> None:
    """A 49.54 step first paid in March counts once, including on the run."""
    ccnl, fact = _abi(), _fact(47)
    days = (date(2026, 2, 28), _MAR, date(2026, 4, 1))
    assert [
        paid_step_increase(ccnl, "3A4", fact, _FEB, day, request=None, category=None)
        for day in days
    ] == [Decimal(0), Decimal("49.54"), Decimal("49.54")]
