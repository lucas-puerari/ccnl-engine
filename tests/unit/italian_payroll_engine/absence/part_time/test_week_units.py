"""Direct tests of the equivalent-week allocation and its deduction bases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.part_time import services
from italian_payroll_engine.absence.part_time.services import (
    _spans,
    with_equivalent_weeks,
)
from italian_payroll_engine.absence.part_time.week.rules import (
    dates,
    deduction_bounds,
    equivalent_days,
    limited_top_up,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.day.unit.rules import ordinary_segment_pay
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_MON, _TUE, _WED, _THU, _FRI, _SAT, _SUN = dates(date(2026, 6, 8), date(2026, 6, 14))
_MONTH = (date(2026, 6, 1), date(2026, 6, 30))
_QUOTA = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
_CHAIN = MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=())
_ROSTER = frozenset({0, 1, 2})


def test_occupational_accident_and_exclusions() -> None:
    """The accident day stays paid; an excluded waiting day is not debited."""
    found = equivalent_days(
        _QUOTA, _MONTH, _ROSTER, {_TUE, _WED}, frozenset(), {_MON}, whole_month=True
    )
    assert found == {_TUE: (_TUE,), _WED: (_WED, _THU, _FRI, _SAT)}
    assert deduction_bounds(found, _WED, _WED, frozenset({_THU})) == (
        Decimal(1),
        Decimal(4),
    )
    assert deduction_bounds(found, _TUE, _TUE) == (Decimal(0), Decimal(1))


@pytest.mark.parametrize(
    "method",
    [
        DailyDivisorMethod.BY_30,
        DailyDivisorMethod.BY_HOURLY,
        DailyDivisorMethod.BY_MONTH_HOURS,
    ],
)
def test_non_applicable_quota(method: DailyDivisorMethod) -> None:
    """The same complete roster week is not allocated for these quotas."""
    quota = DailyQuota(method, Decimal(30))
    assert (
        equivalent_days(
            quota,
            _MONTH,
            _ROSTER,
            {_MON, _TUE, _WED},
            frozenset(),
            set(),
            whole_month=True,
        )
        == {}
    )


def test_no_roster_days_held_or_no_report_in_period() -> None:
    """An off-roster span or a span in another month cannot complete a week."""
    for reported in ({_THU, _FRI}, {date(2026, 5, 27)}):
        assert (
            equivalent_days(
                _QUOTA, _MONTH, _ROSTER, reported, frozenset(), set(), whole_month=True
            )
            == {}
        )
    assert (
        equivalent_days(
            _QUOTA, _MONTH, frozenset(), {_MON}, frozenset(), set(), whole_month=True
        )
        == {}
    )


@pytest.mark.parametrize("keep_day", [False, True])
def test_july_reaches_the_divisor_only_without_work(*, keep_day: bool) -> None:
    """The divisor caps a 27-day July and reserves one unit for Monday if worked."""
    july = (date(2026, 7, 1), date(2026, 7, 31))
    reported = set(dates(*july))
    monday = date(2026, 7, 6)
    if keep_day:
        reported.remove(monday)
    found = equivalent_days(
        _QUOTA, july, _ROSTER, reported, frozenset(), set(), whole_month=True
    )
    assert deduction_bounds(found, *july) == (
        Decimal(0),
        Decimal(25 if keep_day else 26),
    )


def test_protected_and_overlapping_spans() -> None:
    """Only disjoint reported days take part, and the accident is protected."""
    accident = WorkInjuryEvent(_MON, _WED)
    later = SicknessEpisode("later", _THU, _FRI)
    assert _spans((later, None, accident), _MON, _WED) == ({_TUE, _WED}, {_MON})
    assert _spans((accident, later), _TUE, _FRI) == ({_TUE, _WED, _THU, _FRI}, set())
    assert _spans((accident, SicknessEpisode("overlap", _WED, _FRI)), _MON, _FRI) == (
        set(),
        set(),
    )


def test_inapplicable_runs_do_not_attach_ordinary_days() -> None:
    """No quota, employed dates, pattern or monthly pay means no allocation."""
    request = SimpleNamespace(work_pattern=None)
    monthly = cast(
        "RunContext",
        SimpleNamespace(request=request, proration=SimpleNamespace(hourly=None)),
    )
    hourly = cast(
        "RunContext",
        SimpleNamespace(request=request, proration=SimpleNamespace(hourly=object())),
    )
    assert with_equivalent_weeks(None, monthly, _MONTH) is None
    assert with_equivalent_weeks(_QUOTA, monthly, None) is _QUOTA
    assert with_equivalent_weeks(_QUOTA, monthly, _MONTH) is _QUOTA
    assert with_equivalent_weeks(_QUOTA, hourly, _MONTH) is _QUOTA


@pytest.mark.parametrize("hourly", [True, False])
def test_a_vertical_month_reads_holidays_through_the_last_sunday(
    monkeypatch: pytest.MonkeyPatch, *, hourly: bool
) -> None:
    """The paid dates stop Wednesday, but the complete roster week ends Sunday."""
    pattern = WorkPattern((Decimal(8),) * 3 + (Decimal(0),) * 4, frozenset({6}))
    vacation = SicknessEpisode("week", _MON, _SUN)
    request = SimpleNamespace(work_pattern=pattern, events=(vacation,))
    holidays = Mock()
    national = frozenset({_FRI})
    holidays.load_national_holidays.return_value.between.return_value = national
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=request,
            repo=holidays,
            proration=SimpleNamespace(
                hourly=object() if hourly else None, partial=True
            ),
        ),
    )
    assert with_equivalent_weeks(None, ctx, (_TUE, _WED)) is None
    assert with_equivalent_weeks(_QUOTA, ctx, None) is _QUOTA
    allocation = {_TUE: (_TUE,)}
    allocate = Mock(return_value=allocation)
    monkeypatch.setattr(services, "equivalent_days", allocate)
    result = with_equivalent_weeks(_QUOTA, ctx, (_TUE, _WED))
    if hourly:
        assert result is _QUOTA
        allocate.assert_not_called()
    else:
        assert result is not None
        assert result.ordinary_days == allocation
        holidays.load_national_holidays.return_value.between.assert_called_once_with(
            _MON, _SUN
        )
        allocate.assert_called_once_with(
            _QUOTA,
            (_TUE, _WED),
            _ROSTER,
            set(dates(_MON, _SUN)),
            national,
            set(),
            whole_month=False,
        )


def test_month_pay_uses_cumulative_deduction_not_new_waiting_units() -> None:
    """Ordinary pay can have four units on Wednesday while waiting still has one."""
    quota = DailyQuota(
        _QUOTA.method, _QUOTA.divisor, ordinary_days={_WED: (_WED, _THU, _FRI, _SAT)}
    )
    pay = MonthPay(_CHAIN, quota, 0, Decimal(0))
    assert pay.ordinary(_WED, _WED) == (Decimal(4), Decimal(400))
    assert pay.deducted(_WED, _WED) == (Decimal(1), Decimal(100))
    assert pay.ordinary(_WED, _TUE) == (Decimal(0), Decimal(0))


@pytest.mark.parametrize("net_basis", [False, True])
@pytest.mark.parametrize(
    ("end", "waiting", "insurer"),
    [
        (_WED, 3, 0),
        (_SUN, 3, 150),
        (_WED, 0, 150),
        (_SUN, 0, 300),
    ],
)
def test_hundred_percent_sickness_target_keeps_insurer_units(
    *,
    net_basis: bool,
    end: date,
    waiting: int,
    insurer: int,
) -> None:
    """EUR 600 lost, no excess pay, and the insurer uses only reported units."""
    allocation = equivalent_days(
        _QUOTA,
        _MONTH,
        _ROSTER,
        set(dates(_MON, end)),
        frozenset(),
        set(),
        whole_month=True,
    )
    terms = SicknessTerms(
        quota=DailyQuota(
            _QUOTA.method,
            _QUOTA.divisor,
            ordinary_days=allocation,
        ),
        chain=_CHAIN,
        rules=SickPayRules(
            InpsSickPayRates(
                carenza_days=waiting,
                bands=[
                    SickPayBand(day_from=waiting + 1, day_to=180, rate=Decimal("0.5"))
                ],
                annual_max_days=180,
                coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
            ),
            True,
            SicknessRules(
                carenza_integration_rate=Decimal(1),
                full_pay_integration_rate=Decimal(1),
                net_basis=net_basis,
            ),
        ),
        employee_rate=Decimal("0.1"),
    )
    pay = episode_pay(SicknessEpisode("sick", _MON, end), (_MON, end), terms)
    assert pay is not None
    assert pay.absence == Decimal(600)
    assert pay.inps == insurer
    factor = Decimal("0.9") if net_basis else Decimal(1)
    restored = ((pay.carenza + pay.integration) * factor + pay.inps).quantize(
        Decimal("0.01")
    )
    assert restored == pay.absence * factor


@pytest.mark.parametrize(
    ("rate", "unpaid", "expected"),
    [("0.6", False, 100), ("1", True, 100), ("1", False, 400)],
)
def test_a_part_paid_waiting_day_costs_its_own_quota(
    rate: str, expected: int, *, unpaid: bool
) -> None:
    """Wednesday alone, or with the rest of its week when it is paid whole."""
    quota = DailyQuota(
        _QUOTA.method,
        _QUOTA.divisor,
        days_off=frozenset({3}),
        ordinary_days={_WED: (_WED, _THU, _FRI, _SAT)},
    )
    segment = SickDaySegment(
        _WED, _WED, 1, SickDayKind.CARENZA, Decimal(0), Decimal(rate)
    )
    actual = ordinary_segment_pay(segment, quota, _CHAIN, Decimal(100), unpaid=unpaid)
    assert actual == Decimal(expected)


def test_a_part_paid_waiting_day_off_is_not_deducted() -> None:
    """Thursday without work is left out, Friday costs one quota."""
    quota = DailyQuota(
        _QUOTA.method,
        _QUOTA.divisor,
        days_off=frozenset({3}),
        ordinary_days={_THU: (_THU,), _FRI: (_FRI,)},
    )
    segment = SickDaySegment(
        _THU, _FRI, 1, SickDayKind.CARENZA, Decimal(0), Decimal("0.6")
    )
    assert ordinary_segment_pay(segment, quota, _CHAIN, Decimal(100)) == Decimal(100)


def test_certified_sunday_without_a_payable_unit() -> None:
    """An isolated Sunday still has no ordinary deduction or employer pay."""
    rules = SickPayRules(
        InpsSickPayRates(
            carenza_days=3,
            bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
            annual_max_days=180,
            coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
        ),
        True,
        SicknessRules(
            carenza_integration_rate=Decimal(1), full_pay_integration_rate=Decimal(1)
        ),
    )
    episode = SicknessEpisode("sunday", _SUN, _SUN)
    terms = SicknessTerms(quota=_QUOTA, chain=_CHAIN, rules=rules)
    pay = episode_pay(episode, (_SUN, _SUN), terms)
    assert pay is not None
    assert pay.absence == pay.paid == Decimal(0)


def test_ordinary_top_up_ceiling_never_cuts_insurer_pay() -> None:
    """An independently higher insurer entitlement does not receive a top-up."""
    assert limited_top_up(Decimal(1), Decimal(100), Decimal(110), Decimal(1)) == 0
    assert limited_top_up(Decimal(50), Decimal(100), Decimal(49), Decimal(1)) == 50
    pay = MonthPay(_CHAIN, _QUOTA, 0, Decimal(0))
    assert (
        pay.limit_ordinary_top_up(
            _MON, Decimal(1), Decimal(100), Decimal(110), net_basis=False
        )
        == 1
    )
