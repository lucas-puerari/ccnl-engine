"""What the handler asks about the employer and the worker beside the pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.handlers import _handle_sickness_episode
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present

_ZERO = Decimal(0)


def _codes(
    first: date,
    *,
    section_unstated: bool = False,
    category_holidays: frozenset[date] = frozenset(),
    ccnl_id: str = "logistica-trasporto-confetra",
) -> list[tuple[str, str | None, bool]]:
    work = present(load_ccnl(ccnl_id).work_rules)
    clause = present(work.sickness_rules)
    terms = SicknessTerms(
        employed=(first.replace(day=1), first.replace(day=28)),
        rules=SickPayRules(load_sick_pay_rates(), True, clause),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=_ZERO, allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        holidays=load_national_holidays(),
        section_unstated=section_unstated,
        category_holidays=category_holidays,
    )
    ctx = _EventHandlerCtx(
        evt_id="sick",
        cp=CompetencePeriod(year=first.year, month=first.month),
        payment_date=first.replace(day=27),
        resolver=load_policy_resolver(),
        context=PolicyContext(year=first.year, as_of=first.replace(day=1)),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=_ZERO,
        cumulative_taxed=_ZERO,
        sickness=terms,
        calendar_advance=CalendarAdvance(),
    )
    episode = SicknessEpisode("sick", first, first.replace(day=first.day + 7))
    effect = _handle_sickness_episode(episode, ctx)
    return [(i.code, i.fact, i.blocks) for i in effect.issues]


_SECTION = ("missing_fact", "legacy_section_applicable", True)


def test_a_holiday_in_the_illness_asks_the_section() -> None:
    """25 April 2026 falls in the sick week, and the section is not known."""
    assert _SECTION in _codes(date(2026, 4, 20))


@pytest.mark.parametrize("unstated", [False, True])
def test_a_ccnl_with_a_section_of_its_own_sickness_asks_without_a_holiday(
    unstated: bool,
) -> None:
    """A week of March with no holiday: asked once, only when it matters."""
    codes = _codes(date(2026, 3, 9), section_unstated=unstated)

    assert codes.count(_SECTION) == int(unstated)


def test_a_holiday_paid_by_category_asks_the_category() -> None:
    """A holiday the worker is paid less than in full."""
    day = date(2026, 4, 25)

    codes = _codes(
        date(2026, 4, 20),
        category_holidays=frozenset({day}),
        ccnl_id="commercio-confcommercio",
    )

    assert ("absence_holiday_category_unknown", "category", True) in codes
