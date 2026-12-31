"""The chain of a month split by a promotion, component by component."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import (
    MonthSegment,
    _by_the_hour,
    _method,
    _shared,
    blended,
    blended_segments,
    month_change,
    segment_shares,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    without_daily_quota,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_SHARE = Decimal(1) / Decimal(3)


def _allowance(code: str) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {
            "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": "1"}]
        },
    })


def test_each_component_takes_its_share_of_each_level() -> None:
    """A third after: base, seniority, a shared and a one-sided allowance."""
    before = MonthlyPayChain(
        base=Decimal(300),
        seniority=Decimal(30),
        allowances=((_allowance("A"), Decimal(60)), (_allowance("OLD"), Decimal(9))),
        limitations=("before",),
        seniority_excluded_from=frozenset({13}),
    )
    after = MonthlyPayChain(
        base=Decimal(600),
        seniority=Decimal(60),
        allowances=((_allowance("A"), Decimal(90)), (_allowance("NEW"), Decimal(12))),
        limitations=("after",),
        seniority_excluded_from=frozenset({14}),
    )
    chain = blended(before, after, _SHARE)

    assert (chain.base, chain.seniority) == (Decimal(400), Decimal(40))
    assert {a.code: v for a, v in chain.allowances} == {
        "A": Decimal(70),
        "OLD": Decimal(6),
        "NEW": Decimal(4),
    }
    assert chain.limitations == ("after",)
    assert chain.seniority_excluded_from == frozenset({14})


def _chain(base: str, **allowances: str) -> MonthlyPayChain:
    return MonthlyPayChain(
        base=Decimal(base),
        seniority=Decimal(0),
        allowances=tuple((_allowance(k), Decimal(v)) for k, v in allowances.items()),
    )


@pytest.mark.parametrize(
    ("first", "last"), [(True, False), (False, True), (False, False)]
)
def test_a_part_that_waits_for_the_category_marks_the_month(
    first: bool, last: bool
) -> None:
    """Increments left out of one part of the month are left out of the month."""
    one = replace(_chain("300"), seniority_by_category=first, limitations=("one",))
    two = replace(_chain("600"), seniority_by_category=last, limitations=("two",))
    asked = first or last

    assert blended(one, two, _SHARE).seniority_by_category is asked
    mixed = blended_segments(((one, 1 - _SHARE), (two, _SHARE)))
    assert mixed.seniority_by_category is asked
    assert mixed.limitations == ("two",)


def test_an_amount_equal_on_both_levels_is_not_split() -> None:
    """Half a month each: 0.01 apart is 0.005 + 0.005, rounded 0.01 + 0.01."""
    half = Decimal("0.5")
    before = replace(_chain("0.01", E="0.01", ONE="0.01"), seniority=Decimal("0.01"))
    after = replace(_chain("0.01", E="0.01", ONE="0.03"), seniority=Decimal("0.01"))
    chain = blended(before, after, half)

    assert (chain.base, chain.seniority) == (Decimal("0.01"), Decimal("0.01"))
    assert {a.code: v for a, v in chain.allowances} == {
        "E": Decimal("0.01"),
        "ONE": Decimal("0.01") + Decimal("0.02"),
    }


def test_the_stretches_keep_an_amount_equal_on_every_one() -> None:
    """At 6/22, 9/22 and 7/22 apart 31.00 is 8.45 + 12.68 + 9.86 = 30.99."""
    shares = (Decimal(6) / 22, Decimal(9) / 22, Decimal(7) / 22)
    chains = (
        _chain("31.00", E="31.00", PART="31.00"),
        _chain("31.00", E="31.00"),
        _chain("62.00", E="31.00", PART="31.00"),
    )
    chain = blended_segments(tuple(zip(chains, shares, strict=True)))

    assert chain.base == Decimal("8.45") + Decimal("12.68") + Decimal("19.73")
    assert {a.code: v for a, v in chain.allowances} == {
        "E": Decimal("31.00"),
        "PART": Decimal("8.45") + Decimal("9.86"),
    }
    equal = blended_segments(tuple(zip((chains[0],) * 3, shares, strict=True)))
    assert equal.base == Decimal(31)


def test_shared_returns_a_decimal_for_an_empty_component() -> None:
    """The empty component remains an amount of zero euros."""
    amount = _shared([], 2)
    assert isinstance(amount, Decimal)
    assert amount == Decimal(0)


@pytest.mark.parametrize(
    ("rest", "after"), [(Weekday.SUNDAY, 14), (Weekday.MONDAY, 13)]
)
def test_a_month_without_an_employment_period_is_the_calendar_month(
    rest: Weekday, after: int
) -> None:
    """March 2026: 26 Mondays to Saturdays, 14 from Monday 16.

    With the rest on Monday, 26 Tuesdays to Sundays and 13 from the 16th.
    """
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            month_segments=(),
            seniority=SeniorityFact(
                0,
                date(2026, 1, 1),
                SenioritySource.PAYSLIP,
                promotion=SeniorityPromotion(date(2026, 3, 16), "5"),
            ),
            period_id=PeriodId(year=2026, month=3),
            employment_period=None,
            weekly_rest_day=rest,
            level_code="4",
            roles=None,
            category=None,
        ),
    )
    change = month_change(
        request, load_ccnl("commercio-confcommercio"), RunKind.REGULAR
    )
    assert change is not None
    assert change.share == Decimal(after) / Decimal(26)
    assert change.from_level == "5"


@pytest.mark.parametrize(
    ("ccnl", "reason"),
    [
        (
            DEGRADED,
            "the CCNL sets no daily quota whose payable days split the month",
        ),
        (
            "edilizia-ance",
            "a worker paid by the hour has no monthly pay to split",
        ),
    ],
)
def test_the_rejection_names_the_promotion(ccnl: str, reason: str) -> None:
    """The message, the field and the feature of a month that cannot split."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            month_segments=(),
            seniority=SeniorityFact(
                0,
                date(2026, 1, 1),
                SenioritySource.PAYSLIP,
                promotion=SeniorityPromotion(date(2026, 3, 16), "5"),
            ),
            period_id=PeriodId(year=2026, month=3),
            employment_period=None,
            weekly_rest_day=Weekday.SUNDAY,
            level_code="4",
            roles=None,
            category=None,
        ),
    )
    with pytest.raises(InvalidInputError) as error:
        month_change(request, _loaded(ccnl), RunKind.REGULAR)
    assert str(error.value).endswith(
        f"a change of level inside the month of the run cannot be paid: {reason}"
    )
    assert (error.value.field, error.value.feature) == (
        "SeniorityFact.promotion",
        "employment_change",
    )


@pytest.mark.parametrize(
    ("level", "before", "refused"),
    [("B4", "B2", True), ("D3", "B4", True), ("D3", "D1", False)],
)
def test_a_level_paid_by_the_hour_on_either_side(
    level: str, before: str, *, refused: bool
) -> None:
    """Portieri: B4 is paid by the hour, D1 and D3 by the month."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            month_segments=(),
            seniority=SeniorityFact(
                0,
                date(2026, 1, 1),
                SenioritySource.PAYSLIP,
                promotion=SeniorityPromotion(date(2026, 3, 16), before),
            ),
            period_id=PeriodId(year=2026, month=3),
            employment_period=None,
            weekly_rest_day=Weekday.SUNDAY,
            level_code=level,
            roles=None,
            category=None,
        ),
    )
    ccnl = load_ccnl("portieri-fabbricati-confedilizia")
    if not refused:
        assert month_change(request, ccnl, RunKind.REGULAR) is not None
        return
    with pytest.raises(InvalidInputError, match="has no monthly pay to split"):
        month_change(request, ccnl, RunKind.REGULAR)


def _loaded(ccnl_id: str) -> CCNL:
    """Return the bundled CCNL, without its daily quota when it is degraded.

    Returns:
        The CCNL with slug ``ccnl_id``.
    """
    ccnl = load_ccnl(ccnl_id)
    return without_daily_quota(ccnl) if ccnl_id == DEGRADED else ccnl


@pytest.mark.parametrize(
    ("segments", "change"),
    [
        ((("5", None), ("5", Decimal(20))), "a change of hours"),
        ((("5", None), ("4", None)), "a change of level"),
        ((("5", None), ("4", Decimal(20))), "a change of level and hours"),
        ((("5", None), ("5", None)), "a change of terms"),
    ],
    ids=["hours", "level", "both", "neither"],
)
def test_the_rejection_names_what_the_stretches_change(
    segments: tuple[tuple[str, Decimal | None], ...], change: str
) -> None:
    """Edilizia pays by the hour: the message says what changes, and where."""
    stretches = tuple(
        MonthSegment(
            date(2026, 3, 1 + 15 * i),
            level,
            None if hours is None else WeeklyHours(hours),
        )
        for i, (level, hours) in enumerate(segments)
    )
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            month_segments=stretches,
            period_id=PeriodId(year=2026, month=3),
            employment_period=None,
            weekly_rest_day=Weekday.SUNDAY,
            roles=None,
            category=None,
        ),
    )
    with pytest.raises(InvalidInputError) as error:
        segment_shares(request, _loaded("edilizia-ance"))
    assert str(error.value).startswith(f"{change} inside the month")
    assert error.value.field == "CompetenceYearPlan.employment_changes"


@pytest.mark.parametrize(
    ("ccnl", "roles", "category", "hourly"),
    [
        ("commercio-confcommercio", None, None, False),
        ("turismo-federalberghi", None, WorkerCategory.IMPIEGATO, False),
        ("turismo-federalberghi", frozenset({"extra"}), None, True),
        ("edilizia-ance", None, WorkerCategory.IMPIEGATO, False),
        ("edilizia-ance", None, WorkerCategory.OPERAIO, True),
        ("edilizia-ance", None, None, True),
    ],
    ids=["no-hourly-pay", "extras-only", "extra", "clerk", "operaio", "unstated"],
)
def test_only_a_worker_paid_by_the_hour_keeps_one_monthly_total(
    ccnl: str,
    roles: frozenset[str] | None,
    category: WorkerCategory | None,
    hourly: bool,
) -> None:
    """Turismo's extras or Edilizia's operai do not stop a clerk's split month."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(roles=roles, category=category),
    )

    assert _by_the_hour(load_ccnl(ccnl), request, ("5", "4")) is hourly


def _october(**facts: object) -> PeriodCalculationRequest:
    """Return a worker who rests on Saturday, in October 2026.

    Returns:
        The facts of the request the split of a month reads.
    """
    stated: dict[str, object] = {
        "month_segments": (),
        "period_id": PeriodId(year=2026, month=10),
        "employment_period": None,
        "weekly_rest_day": Weekday.SATURDAY,
        "level_code": "4",
        "roles": None,
        "category": None,
    }
    return cast("PeriodCalculationRequest", SimpleNamespace(**(stated | facts)))


def test_the_whole_month_is_counted_without_the_rest_day_of_the_worker() -> None:
    """October 2026 has five Saturdays and four Sundays: 26 days, not 27.

    From Friday 16 there are 16 days with three Saturdays: 13.
    """
    seniority = SeniorityFact(
        0,
        date(2026, 1, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 10, 16), "5"),
    )
    change = month_change(
        _october(seniority=seniority),
        load_ccnl("commercio-confcommercio"),
        RunKind.REGULAR,
    )

    assert change is not None
    assert change.share == Decimal(13) / Decimal(26)


@pytest.mark.parametrize(
    ("employment", "days"),
    [
        (None, (13, 13)),
        (EmploymentPeriod(date(2026, 10, 8), date(2026, 10, 20)), (7, 4)),
    ],
    ids=["whole-month", "hire-and-end-inside-month"],
)
def test_the_stretches_are_counted_without_the_rest_day_of_the_worker(
    employment: EmploymentPeriod | None, days: tuple[int, int]
) -> None:
    """Oct 8-15 counts seven days; Oct 16-20 counts four, excluding Saturdays."""
    stretches = (
        MonthSegment(date(2026, 10, 1), "4", None),
        MonthSegment(date(2026, 10, 16), "5", None),
    )
    shares = segment_shares(
        _october(month_segments=stretches, employment_period=employment),
        load_ccnl("commercio-confcommercio"),
    )

    assert shares == tuple(Decimal(n) / Decimal(sum(days)) for n in days)


@pytest.mark.parametrize("segments", [False, True])
def test_no_payable_day_rejects_the_stretch_or_promotion(segments: bool) -> None:
    """The single employed day is the weekly rest, so there is no split basis."""
    day = date(2026, 10, 17)
    ccnl = load_ccnl("commercio-confcommercio")
    request = _october(
        employment_period=EmploymentPeriod(day, day),
        seniority=SeniorityFact(
            1,
            date(2026, 10, 1),
            SenioritySource.PAYSLIP,
            promotion=SeniorityPromotion(day, "5"),
        ),
        month_segments=(MonthSegment(day, "4"),) if segments else (),
    )
    with pytest.raises(InvalidInputError) as raised:
        _ = (
            segment_shares(request, ccnl)
            if segments
            else month_change(request, ccnl, RunKind.REGULAR)
        )
    error = raised.value
    assert (error.field, error.feature) == (
        "CompetenceYearPlan.employment_changes"
        if segments
        else "SeniorityFact.promotion",
        "employment_change",
    )
    assert str(error).endswith(": the employment covers no payable day of the month")


@pytest.mark.parametrize("has_work_rules", [False, True])
def test_method_rejects_missing_quota_on_the_callers_field(
    has_work_rules: bool,
) -> None:
    """Both missing work rules and missing absence quota name the terms plan."""
    ccnl = load_ccnl("commercio-confcommercio")
    rules = ccnl.work_rules
    assert rules is not None
    if has_work_rules:
        rules = rules.model_copy(update={"absence_rules": None})
    ccnl = ccnl.model_copy(update={"work_rules": rules if has_work_rules else None})
    with pytest.raises(InvalidInputError) as raised:
        _method(
            ccnl,
            _october(),
            ("4", "5"),
            ("a change of terms", "CompetenceYearPlan.employment_changes"),
        )
    assert (raised.value.field, raised.value.feature) == (
        "CompetenceYearPlan.employment_changes",
        "employment_change",
    )
    assert str(raised.value).endswith(
        "the CCNL sets no daily quota whose payable days split the month"
    )
