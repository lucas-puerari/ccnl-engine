"""Hourly run facts and the provenance of category-dependent premiums."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.hourly.services import (
    _by_category,
    hourly_terms,
)
from italian_payroll_engine.working_time.inputs import OvertimeKind
from tests.mutation.italian_payroll_engine.working_time.category.builders import (
    SUNDAY,
    TERME,
    context,
)

_D = Decimal


def test_six_day_full_time_week_keeps_the_entire_hourly_contract() -> None:
    """D.Lgs. 81/2015 art. 5: five worked days of six are vertical, even at 40h.

    The full-time 40/40 week pays the entire monthly salary, not a part-time
    fraction; the March employment window ends on the 31st.
    """
    ctx = context("commercio-confcommercio", "4")
    pattern = WorkPattern(weekday_hours=(_D(8),) * 5 + (_D(0),) * 2)
    request = replace(
        ctx.request,
        weekly_hours=WeeklyHours(_D(40)),
        full_time_weekly_hours=WeeklyHours(_D(40)),
        full_time_week_days=6,
        category=WorkerCategory.IMPIEGATO,
        work_pattern=pattern,
    )
    assert ctx.contract.ccnl.ruleset is not None
    identity = ctx.contract.ccnl.ruleset.model_copy(
        update={"id": "ccnl/contract", "version": "2026.1"}
    )
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": identity})
    ctx = replace(
        ctx,
        request=request,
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
        ruleset="ccnl/contract",
        version="2026.1",
        full_time_week_days=6,
        employed=(date(2026, 3, 1), date(2026, 3, 31)),
        schedule_covered=True,
    )


def test_category_bands_retain_the_competence_year_and_unstated_roles() -> None:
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
    ctx = context("commercio-confcommercio", "4")
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))

    terms = hourly_terms(ctx)

    assert (terms.ruleset, terms.version) == ("ccnl/commercio-confcommercio", "2026")
