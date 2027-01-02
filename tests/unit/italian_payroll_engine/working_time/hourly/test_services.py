"""Hourly run facts and the provenance of category-dependent premiums."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import (
    PublicEndOfService,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import ContributableHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.services import (
    _by_category,
    hourly_terms,
)
from italian_payroll_engine.working_time.inputs import OvertimeKind
from italian_payroll_engine.working_time.supplement.policies import resolve_supplement
from tests.unit.italian_payroll_engine.builders import run_context
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    SUNDAY,
    TERME,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_D = Decimal
_COMMERCIO = "commercio-confcommercio"
_FULL, _HALF = WeeklyHours(_D(40)), WeeklyHours(_D(20))


def _build(request: PeriodCalculationRequest) -> RunContext:
    """Resolve the facts of the request without running payroll.

    Returns:
        The run context for the stated employment and period.
    """
    return build_context(request, bundled_repository(), bundled_policies())


def test_six_day_full_time_week_keeps_the_entire_hourly_contract() -> None:
    """D.Lgs. 81/2015 art. 5: five worked days of six are vertical, even at 40h.

    The full-time 40/40 week pays the entire monthly salary, not a part-time
    fraction; the March employment window ends on the 31st.
    """
    pattern = WorkPattern(weekday_hours=(_D(8),) * 5 + (_D(0),) * 2)
    ctx = _build(
        replace(
            context(_COMMERCIO, "4").request,
            weekly_hours=_FULL,
            full_time_weekly_hours=_FULL,
            full_time_week_days=6,
            category=WorkerCategory.IMPIEGATO,
            work_pattern=pattern,
            work_province="IT-MI",
            employer=EmployerProfile(Headcount(10), patron_saint_day="12-07"),
        )
    )
    assert ctx.contract.ccnl.ruleset is not None
    identity = ctx.contract.ccnl.ruleset.model_copy(
        update={"id": "ccnl/contract", "version": "2026.1"}
    )
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": identity})
    ctx = replace(
        ctx,
        contract=replace(ctx.contract, ccnl=ccnl),
        proration=replace(ctx.proration, schedule_covered=True),
    )

    assert hourly_terms(ctx) == HourlyTerms(
        ccnl=ccnl,
        chain=ctx.full_time_chain,
        pay_chain=ctx.chain,
        month_chain=ctx.regular_chain,
        level_code="4",
        roles=frozenset(),
        category=WorkerCategory.IMPIEGATO,
        full_time_weekly_hours=_D(40),
        part_time=False,
        day_share=_D(1),
        vertical=True,
        pattern=pattern,
        work_province="IT-MI",
        ruleset="ccnl/contract",
        version="2026.1",
        full_time_week_days=6,
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
        schedule_covered=True,
        patron_saint_day="12-07",
    )


def test_category_bands_keep_the_premiums_for_unstated_roles() -> None:
    """Terme art. 24: level 3 rest-day premiums differ by category and role.

    Two hours on 15 March 2026 use 50% for operai or 65% for impiegati;
    an unstated intermedi role must remain an unresolved premium, not a zero.
    """
    event = OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.REST_DAY)
    ctx = context(TERME, "3", event, roles=None)
    premiums = _by_category(ctx)

    assert len(premiums) == 2
    for category, premium in zip(ctx.contract.by_category, premiums, strict=True):
        worker_category, ccnl = category
        assert premium.category == worker_category
        assert premium.ccnl.levels == ctx.contract.ccnl.levels
        assert premium.ccnl.work_rules is not None
        assert ccnl.work_rules is not None
        assert premium.ccnl.work_rules.time_supplements == (
            ccnl.work_rules.time_supplements
        )
        assert premium.unstated_role_kinds == frozenset({
            "night",
            "holiday",
            "night_holiday",
            "rest_day",
        })
        assert all(b.role is None for b in premium.overtime)


def test_intermedio_role_selects_its_own_category_bands() -> None:
    """Terme art. 24: the intermedio has its own rest-day premium at level 3.

    At two hours on 15 March the intermedio column replaces the ordinary
    worker's rest-day percentage rather than leaving the role unresolved.
    """
    event = OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.REST_DAY)
    terms = hourly_terms(context(TERME, "3", event, roles=frozenset({"intermedio"})))

    for premium in terms.by_category:
        codes = {band.code for band in premium.overtime}
        assert "OT_FESTIVO_INTERMEDI" in codes
        assert "OT_FESTIVO_OLTRE_8_INTERMEDI" in codes
        assert "OT_FESTIVO_OPERAI" not in codes
        assert premium.unstated_role_kinds == frozenset()


def test_contract_without_ruleset_uses_the_competence_year() -> None:
    """The March 2026 hourly rule cites 2026 when no ruleset is recorded."""
    ctx = context(_COMMERCIO, "4")
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))

    terms = hourly_terms(ctx)

    assert (terms.ruleset, terms.version) == ("ccnl/commercio-confcommercio", "2026")


@pytest.mark.parametrize(
    ("weekly", "full_time", "part_time", "day_share"),
    [
        pytest.param(_HALF, _FULL, True, _D("0.5"), id="half-time"),
        pytest.param(None, _FULL, False, _D(1), id="weekly-unstated"),
        pytest.param(_HALF, None, False, _D(1), id="full-time-unstated"),
    ],
)
def test_hourly_share_needs_both_weekly_hours(
    weekly: WeeklyHours | None,
    full_time: WeeklyHours | None,
    part_time: bool,
    day_share: Decimal,
) -> None:
    """Twenty of forty hours is half time; missing hours leave the share whole."""
    ctx = _build(
        replace(
            context(_COMMERCIO, "4").request,
            weekly_hours=weekly,
            full_time_weekly_hours=full_time,
        )
    )

    terms = hourly_terms(ctx)

    assert terms.part_time is part_time
    assert terms.day_share == day_share
    assert terms.turn_hours_share == _D(1)


@pytest.mark.parametrize(
    ("hours", "share", "higher", "lower"),
    [
        ((3, 3, 3, 3, 3, 3, 0), "0.5", "8.91", "4.46"),
        ((6, 6, 6, 0, 0, 0, 0), "1", "17.82", "8.91"),
        ((4, 4, 4, 0, 0, 0, 0), "0.6666666666666666666666666666", "11.88", "5.94"),
    ],
    ids=["horizontal", "vertical", "mixed"],
)
def test_only_the_hours_per_worked_day_scale_hospital_turns(
    hours: tuple[int, ...], share: str, higher: str, lower: str
) -> None:
    """The two Art. 61(b) turn rates scale; 3 night hours still pay 8.22."""
    ctx = _build(
        replace(
            context("sanita-privata-aiop-aris", "D").request,
            weekly_hours=WeeklyHours(_D(sum(hours))),
            full_time_weekly_hours=WeeklyHours(_D(36)),
            full_time_week_days=6,
            work_pattern=WorkPattern(tuple(map(_D, hours))),
        )
    )
    terms = hourly_terms(ctx)
    assert terms.turn_hours_share == _D(share)
    holiday = date(2026, 4, 6)
    over = HolidayWorkEvent(holiday, hours=_D(3), shifts=1, service="over_half_shift")
    half = HolidayWorkEvent(
        holiday, hours=_D(2), shifts=1, service="half_shift_or_less"
    )
    assert resolve_supplement(over, terms).amount == _D(higher)
    assert resolve_supplement(half, terms).amount == _D(lower)
    assert resolve_supplement(
        NightShiftEvent(holiday, hours=_D(3)), terms
    ).amount == _D("8.22")


def test_hourly_shares_follow_the_date_the_weekly_hours_change() -> None:
    """The month starts at 40/40 and switches to 20/40 on 16 March."""
    first, change = date(2026, 3, 1), date(2026, 3, 16)
    ctx = _build(
        replace(
            context(_COMMERCIO, "4").request,
            weekly_hours=_HALF,
            full_time_weekly_hours=_FULL,
            month_segments=(
                MonthSegment(first, "4", _FULL),
                MonthSegment(change, "4", _HALF),
            ),
        )
    )

    assert hourly_terms(ctx).hours_changes == ((first, _D(1)), (change, _D("0.5")))


@pytest.mark.parametrize(
    ("weekly", "expected"),
    [
        pytest.param(_HALF, _D(600), id="half-time"),
        pytest.param(_FULL, _D(300), id="full-time"),
    ],
)
def test_hourly_commission_restates_the_overtime_average_at_full_time(
    weekly: WeeklyHours, expected: Decimal
) -> None:
    """Use the six-month overtime average: 300 / (20/40) or 300 / 1."""
    ctx = _build(
        replace(
            context(_COMMERCIO, "4").request,
            commission=CommissionFacts(
                half_year_average=_D(300), twelve_month_average=_D(120)
            ),
            weekly_hours=weekly,
            full_time_weekly_hours=_FULL,
        )
    )

    assert hourly_terms(ctx).commission == expected


def test_hourly_terms_identify_a_worker_still_in_training() -> None:
    """Ten months into a four-year apprenticeship, hourly pay is apprentice pay."""
    ctx = _build(
        replace(
            context("pulizia-artigianato-confartigianato", "5").request,
            contract_type=Apprentice(10, "1-gruppo-4anni-L5"),
        )
    )

    assert hourly_terms(ctx).apprentice is True


def test_hourly_terms_keep_the_public_tfs_regime() -> None:
    """A local-authority employee hired in January 2000 can remain under TFS."""
    ctx = _build(
        replace(
            context("funzioni-locali-aran", "ISTRUTTORI").request,
            employment_period=EmploymentPeriod(date(2000, 1, 1)),
            public_end_of_service=PublicEndOfService.TFS,
        )
    )

    assert hourly_terms(ctx).tfs is True


@pytest.mark.parametrize(
    ("level", "month", "base"),
    [("A2", 5, "2525.65"), ("A2", 3, "2466.74"), ("A3", 5, "2312.68")],
)
def test_the_hour_of_a_relief_baker_is_that_of_the_rate(
    level: str, month: int, base: str
) -> None:
    """The tabellare and 37%: 1,843.54, 1,800.54 in March, 1,688.09 at A3."""
    ctx = run_context(
        "panificazione-artigianato-confartigianato",
        level,
        month=month,
        roles=frozenset({"turnista_panettiere"}),
        ordinary_hours_worked=ContributableHours(Decimal(40)),
    )

    terms = hourly_terms(ctx)

    assert terms.chain is not None
    assert round(terms.chain.base, 2) == Decimal(base)
    assert terms.chain.base != ctx.full_time_chain.base
