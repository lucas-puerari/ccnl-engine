"""A parental leave by the hour, Metalmeccanico Federmeccanica C3.

C3, 2158.26 EUR a month, hourly divisor 173, an average day of 8 hours:
4 hours of leave on 2 to 5 March 2026, two days of leave of a child born
on 1 June 2025, its maternity ended on 1 September 2025: the 2025 cohort
pays three months at 80% while the child is under six.

- Deduction: 16 hours at 2158.26 / 173: 199.61, out of the INPS and TFR
  bases.
- Indemnity: the daily base on the pay of the run, 2158.26 / 30 plus the
  rateo of the 13th, 2158.26 / 360: 77.937; four half days at 80%: 77.937
  * 0.80 * 4 / 2 = 124.70.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _day_hours,
    _deduction,
    _handle_hourly_parental,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import (
    HourlyDays,
    hourly_top_up,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

D = Decimal
_BORN = date(2025, 6, 1)
_HALF_DAYS = HourlyDays({
    date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
    date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
})


def _leave(
    *days: int, average: Decimal = Decimal(8), born: date = _BORN
) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), average / 2) for d in days),
        born,
        ParentalLeaveTaken(0, 0, 0),
        average,
        protection_ended_on=date(2025, 9, 1),
    )


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_half_day_remaining_under_collective_cap() -> None:
    """With 89.5 of 90 days used, two four-hour days yield one half-day.

    At 2400/30 + 2400/360 = 86.6667 per day, the 50%-less-30%
    supplement for a single half-day is 86.6667 * 0.20 / 2 = 8.67.
    """
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal(4)),
            LeaveHours(date(2026, 3, 3), Decimal(4)),
        ),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=Decimal("89.5"),
    )
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    rule = work_rules.insured_absence.parental
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(2400) / 30 + Decimal(2400) / 360,
        rule,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal("8.67"), Decimal("0.5"))


def test_no_daily_quota_blocks_hourly_leave() -> None:
    """Without a CCNL absence quota nothing is posted or decided."""
    effect = _handle_hourly_parental(
        _leave(2), event_context(_req(3), daily_quota=False)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "parental_leave",
        True,
    )


def test_missing_hourly_rate_retains_statutory_pay_but_blocks_the_deduction() -> None:
    """EUR 2158.26 x 13/12 over 30 at 80% for two half-days; no wage deduction."""
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    effect = _handle_hourly_parental(_leave(2, 3), replace(ctx, hourly=HourlyTerms()))
    advance = (D("2158.26") * 13 / 12 / 30 * D(".8")).quantize(D(".01"))
    assert [(i.kind, i.amount) for i in effect.items] == [("maternity_item", advance)]
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.inputs["deduction"]) == (
        CalculationStatus.INCOMPLETE,
        "parental_hours_underived",
        D(0),
    )
    (issue,) = (i for i in effect.issues if i.code == "parental_hours_underived")
    assert issue.blocks


def test_abi_clause_does_not_require_a_declaration_of_local_agreement() -> None:
    """With the ABI rule, silence about a local agreement is not a blocker."""
    req = _req(3, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO)
    ctx = event_context(req)
    leave = _leave(2, 3, average=D("7.5"))
    effect = _handle_hourly_parental(leave, ctx)
    assert not [
        i for i in effect.issues if i.code.startswith("parental_hourly_agreement")
    ]
    with_local = _handle_hourly_parental(
        replace(leave, local_hourly_agreement=True), ctx
    )
    assert [
        (i.code, i.blocks)
        for i in with_local.issues
        if i.code.startswith("parental_hourly_agreement")
    ] == [("parental_hourly_agreement_unmodelled", True)]


@pytest.mark.parametrize("hours", [".99", "1", "1.01"])
def test_abi_hourly_minimum(hours: str) -> None:
    """ABI sets a one-hour minimum and a 7.5-hour equivalent day."""
    ctx = event_context(
        _req(3, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO)
    )
    terms = present(ctx.insured)
    leave = replace(_leave(2), hours=(LeaveHours(date(2026, 3, 2), D(hours)),))
    if hours == ".99":
        with pytest.raises(InvalidInputError) as error:
            _day_hours(leave, terms)
        assert (error.value.field, error.value.feature) == (
            "HourlyParentalLeaveEvent.hours",
            "parental_leave",
        )
        assert (
            str(error.value) == "the CCNL requires at least 1 hour(s) of leave per day"
        )
    else:
        assert _day_hours(leave, terms) == D("7.5")


def test_missing_autorimesse_history_withholds_only_the_ccnl_top_up() -> None:
    """Before any top-up the 30% INPS amount is 2400 x 14/12 / 30 x 30%."""
    leave = replace(
        _leave(2, 3, born=date(2022, 6, 1)),
        protection_ended_on=None,
        parental_base_pay=InpsSicknessBase(D(2400), D(0)),
    )
    ctx = event_context(
        _req(3, slug="autorimesse-ic35", level="C4", category=WorkerCategory.IMPIEGATO)
    )
    effect = _handle_hourly_parental(leave, ctx)
    assert [
        (i.kind, i.amount) for i in effect.items if i.kind != "absence_deduction"
    ] == [("maternity_item", D(28))]
    assert effect.decisions[0].inputs["integration"] == D(0)
    (issue,) = (i for i in effect.issues if i.code == "parental_top_up_history_unknown")
    assert (issue.fact, issue.status, issue.blocks) == (
        "topped_up_days_before",
        CalculationStatus.INCOMPLETE,
        True,
    )


def test_university_deducts_the_daily_quota_for_the_share_of_day() -> None:
    """Art. 102: three absent hours of a six-hour day take half of EUR 2132.25/30."""
    req = _req(
        3,
        slug="universita-aran",
        level="COLLABORATORE",
        category=WorkerCategory.IMPIEGATO,
    )
    ctx = event_context(req)
    deduction = _deduction(
        _leave(2, average=D(6)),
        (date(2026, 3, 1), date(2026, 3, 31)),
        present(ctx.insured),
        ctx,
    )
    assert deduction == (D("2132.25") / 30 / 2).quantize(D(".01"))


def test_university_scales_the_equivalent_day_for_part_time() -> None:
    """Art. 102: a half-time employee has a three-hour equivalent day, not six."""
    req = replace(
        _req(
            3,
            slug="universita-aran",
            level="COLLABORATORE",
            category=WorkerCategory.IMPIEGATO,
        ),
        weekly_hours=WeeklyHours(D(18)),
        full_time_weekly_hours=WeeklyHours(D(36)),
    )
    assert _day_hours(_leave(2), present(event_context(req).insured)) == D(3)


def test_professional_offices_divide_month_hours_by_statutory_days() -> None:
    """The Studios clause converts 174 monthly hours into 30 equivalent days."""
    req = _req(
        3,
        slug="studi-professionali-confprofessioni",
        level="3",
        category=WorkerCategory.IMPIEGATO,
    )
    terms = present(event_context(req).insured)
    assert _day_hours(_leave(2), terms) == D("5.8")


def test_standard_only_supplement_excludes_single_parent() -> None:
    """The 50% rule excludes enhanced statutory months of a sole parent."""
    leave = replace(_leave(2, 3), single_parent=True, topped_up_days_before=Decimal(0))
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(100),
        work_rules.insured_absence.parental,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal(0), Decimal(0))
