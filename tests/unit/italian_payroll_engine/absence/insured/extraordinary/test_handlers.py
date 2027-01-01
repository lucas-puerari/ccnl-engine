"""The extraordinary leave, paid by INPS on the last pay up to a yearly maximum.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, 13 monthly
payments a year.  By hand (art. 42 c. 5-ter D.Lgs. 151/2001):

- the whole of March 2026, last pay 2158.26: 2158.26 * 13 / 365 =
  76.869534 a day, below the 2026 maximum of 119.14, for 31 days = 2382.96;
  the whole monthly pay 2158.26 is deducted;
- last pay 4000.00: 142.47 a day, capped at 119.14, 31 days = 3693.34;
- a year the bundle does not list is paid uncapped: 4416.44;
- a leap year divides by 366 (INPS circ. 64/2001 par. 4): 4000.00 * 13 /
  366 = 142.076503 a day, for the 29 days of February 2028 = 4120.22.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.extraordinary.handlers import (
    _handle_extraordinary_leave,
    _indemnity,
)
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import ExtraordinaryLeaveEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory, WorkPattern
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

D = Decimal
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))


def test_a_leap_year_divides_by_366() -> None:
    """February 2028: 29 days of 4000.00 * 13 / 366, no 2028 maximum listed."""
    rates = load_insured_absence_rates().extraordinary_leave

    amount, unknown = _indemnity(
        date(2028, 2, 1), date(2028, 2, 29), Decimal(4000) * 13, rates
    )

    assert (amount, unknown) == (Decimal("4120.22"), {2028})


@pytest.mark.parametrize(
    ("daily", "payable"),
    [("119.13", "119.13"), ("119.14", "119.14"), ("119.15", "119.14")],
)
def test_2026_daily_ceiling_includes_the_limit(daily: str, payable: str) -> None:
    """The 2026 INPS daily maximum of EUR 119.14 limits each calendar day."""
    rates = load_insured_absence_rates().extraordinary_leave
    amount, unknown = _indemnity(_MARCH[0], _MARCH[0], D(daily) * 365, rates)
    assert (amount, unknown) == (D(payable), set())


def _effect(
    last: Decimal | None,
    *,
    vertical: bool = False,
    days: int | None = None,
    ceiling_missing: bool = False,
) -> EventEffect:
    """Build a March request, optionally with a three-day working week.

    Returns:
        The extraordinary leave handler's monetary effect and decisions.
    """
    event = ExtraordinaryLeaveEvent(*_MARCH, last, last_month_paid_days=days)
    req = _req(3, event, category=WorkerCategory.IMPIEGATO)
    if vertical:
        req = replace(
            req,
            weekly_hours=WeeklyHours(D(24)),
            work_pattern=WorkPattern(
                weekday_hours=(D(8), D(8), D(8), D(0), D(0), D(0), D(0))
            ),
        )
    ctx = event_context(req)
    if ceiling_missing:
        # A bundle whose published tables do not yet include the run year.
        insured = present(ctx.insured)
        rates = insured.rates.extraordinary_leave.model_copy(
            update={
                "daily_ceilings": tuple(
                    c
                    for c in insured.rates.extraordinary_leave.daily_ceilings
                    if c.year != 2026
                ),
            }
        )
        ctx = replace(
            ctx,
            insured=replace(
                insured,
                rates=insured.rates.model_copy(update={"extraordinary_leave": rates}),
            ),
        )
    return _handle_extraordinary_leave(event, ctx)


def test_extraordinary_leave_does_not_post_without_an_absence_quota() -> None:
    """The leave cannot replace ordinary pay without the CCNL quota."""
    event = ExtraordinaryLeaveEvent(*_MARCH, D(2000))
    effect = _handle_extraordinary_leave(
        event, event_context(_req(3), daily_quota=False)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "extraordinary_leave",
        True,
    )


@pytest.mark.parametrize("day", [date(2026, 2, 28), date(2026, 4, 1)])
def test_leave_outside_the_run_month_is_refused(day: date) -> None:
    """The error identifies the extraordinary leave sent to the wrong run."""
    event = ExtraordinaryLeaveEvent(day, day, D(1300))
    ctx = event_context(_req(3, event, category=WorkerCategory.IMPIEGATO))

    with pytest.raises(InvalidInputError, match="must be passed to the run") as error:
        _handle_extraordinary_leave(event, ctx)

    assert error.value.field == "ExtraordinaryLeaveEvent"
    assert error.value.feature == "extraordinary_leave"


def test_full_month_deducts_ordinary_pay_but_insurer_pays_calendar_days() -> None:
    """Art. 42 c. 5-quinquies: the unpaid month accrues no TFR or ordinary INPS pay."""
    effect = _effect(D(2000))
    ordinary = D("2158.26")
    advance = (D(2000) * 13 / 365 * 31).quantize(D(".01"))
    lost, insurer = effect.items
    assert lost.kind == "absence_deduction"
    assert insurer.kind == "maternity_item"
    assert (lost.item_id, insurer.item_id) == ("evt0_abs", "evt0_inps")
    assert (lost.amount, lost.absence_days) == (ordinary, D(26))
    assert (insurer.amount, insurer.absence_days) == (advance, D(31))
    assert (effect.tfr_delta, effect.inps_delta, effect.cover) == (
        -ordinary,
        -ordinary,
        DayCover.INSURER,
    )
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "ccnl_treatment_applied",
        advance,
    )
    assert not effect.issues


@pytest.mark.parametrize(
    ("vertical", "days", "divisor", "code", "fact"),
    [
        (False, None, 365, None, None),
        (False, 16, 365, None, None),
        (True, 16, 192, None, None),
        (True, None, 365, "extraordinary_paid_days_unknown", "last_month_paid_days"),
    ],
)
def test_vertical_part_time_uses_paid_days_when_stated(
    days: int | None,
    divisor: int,
    code: str | None,
    fact: str | None,
    *,
    vertical: bool,
) -> None:
    """INPS circ. 64/2001: vertical part time divides the twelfth by paid days."""
    effect = _effect(D(1300), vertical=vertical, days=days)
    assert effect.decisions[0].amount == (D(1300) * 13 * 31 / divisor).quantize(
        D(".01")
    )
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == (
        [] if code is None else [(code, fact, True)]
    )
    if code is not None:
        assert "full-time measure meanwhile" in effect.issues[0].message
        assert effect.decisions[0].reason_code == code


def test_a_whole_vertical_roster_week_deducts_six_ordinary_quotas() -> None:
    """Missing all three roster days deducts an equivalent full-time week.

    March 9-11 are Monday to Wednesday. The CCNL divisor of 26 counts
    Monday to Saturday: six quotas of the 60% salary (EUR 1294.96) are EUR 298.84.
    """
    event = ExtraordinaryLeaveEvent(
        date(2026, 3, 9), date(2026, 3, 11), D(1300), last_month_paid_days=16
    )
    request = replace(
        _req(3, event, category=WorkerCategory.IMPIEGATO),
        weekly_hours=WeeklyHours(D(24)),
        full_time_weekly_hours=WeeklyHours(D(40)),
        work_pattern=WorkPattern(
            weekday_hours=(D(8), D(8), D(8), D(0), D(0), D(0), D(0))
        ),
    )
    run = build_context(request, bundled_repository(), bundled_policies())
    ctx = replace(event_context(request), insured=insured_terms(run))

    effect = _handle_extraordinary_leave(event, ctx)

    deduction = effect.items[0]
    assert deduction.kind == "absence_deduction"
    assert (deduction.absence_days, deduction.amount) == (D(6), D("298.84"))


def test_run_pay_stands_in_for_unstated_fixed_pay() -> None:
    """Use the EUR 2158.26 monthly wage meanwhile, but name the blocking fact."""
    effect = _effect(None)
    assert effect.decisions[0].amount == (D("2158.26") * 13 * 31 / 365).quantize(
        D(".01")
    )
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
        "extraordinary_last_pay_unknown",
        "last_fixed_pay",
        CalculationStatus.PROVISIONAL,
        IssueCause.FACT,
        True,
    )
    assert effect.decisions[0].reason_code == issue.code
    assert "the monthly pay of the run meanwhile" in issue.message
    assert issue.capability == "extraordinary_leave"


def test_missing_ceiling_keeps_the_uncapped_amount_provisional() -> None:
    """When the daily maximum is missing, pay the whole daily average provisionally."""
    effect = _effect(D(4000), ceiling_missing=True)
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.blocks) == (
        "extraordinary_leave_ceiling_unknown",
        None,
        True,
    )
    assert "for 2026: the days are paid uncapped" in issue.message
    (decision,) = effect.decisions
    assert (decision.reason_code, decision.status, decision.amount) == (
        "extraordinary_leave_ceiling_unknown",
        CalculationStatus.PROVISIONAL,
        (D(4000) * 13 * 31 / 365).quantize(D(".01")),
    )
