"""The parental-leave days an extra month does not accrue before a day.

Turismo art. 161 c. 6 as replaced by the ipotesi of 5 July 2024 (PDF p. 46,
sha256 a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b):
"A decorrere dal 1° dicembre 2027, i periodi di congedo parentale saranno
computati ai fini dell'integrale maturazione e corresponsione della
quattordicesima mensilità".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.parental.models import ParentalLeaveAccrual
from italian_payroll_engine.extra_month.parental.services import (
    kind_non_accruing,
    own_days,
    with_recorded,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.ASSUMED, note="test clause")
_CLAUSE = ParentalLeaveAccrual(
    kinds=(ExtraMonthKind.FOURTEENTH,),
    accrues_from=date(2027, 12, 1),
    provenance=_PROVENANCE,
)
_TAKEN = ParentalLeaveTaken(0, 0, 0)


def _parental(first: date, last: date) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(first, last, date(2025, 1, 10), _TAKEN)


def test_the_days_before_the_cutoff_are_lost_to_the_fourteenth_only() -> None:
    """29 November to 2 December 2027: the two days of November."""
    days = kind_non_accruing(
        _CLAUSE, (_parental(date(2027, 11, 29), date(2027, 12, 2)),)
    )

    assert days == {
        ExtraMonthKind.FOURTEENTH: frozenset({date(2027, 11, 29), date(2027, 11, 30)})
    }


def test_a_leave_from_the_cutoff_loses_nothing() -> None:
    """1 December 2027 is the first day that accrues the fourteenth."""
    assert (
        kind_non_accruing(_CLAUSE, (_parental(date(2027, 12, 1), date(2027, 12, 31)),))
        == {}
    )


def test_only_a_daily_parental_leave_counts() -> None:
    """A maternity leave keeps the ratei; an hourly leave leaves the day worked."""
    events = (
        MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)),
        HourlyParentalLeaveEvent(
            (LeaveHours(date(2026, 4, 7), Decimal(4)),),
            date(2025, 6, 1),
            _TAKEN,
            Decimal(8),
        ),
    )

    assert kind_non_accruing(_CLAUSE, events) == {}


def test_without_the_clause_no_day_is_lost() -> None:
    """A CCNL that counts the parental leave for every extra month."""
    assert (
        kind_non_accruing(None, (_parental(date(2026, 3, 1), date(2026, 3, 2)),)) == {}
    )


def test_every_kind_of_the_clause_loses_the_days() -> None:
    """A clause on both extra months maps the same days to each."""
    clause = _CLAUSE.model_copy(
        update={"kinds": (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH)}
    )
    day = date(2026, 3, 2)

    assert kind_non_accruing(clause, (_parental(day, day),)) == {
        ExtraMonthKind.THIRTEENTH: frozenset({day}),
        ExtraMonthKind.FOURTEENTH: frozenset({day}),
    }


def test_a_clause_names_at_least_one_extra_month() -> None:
    """An empty ``kinds`` would be a clause with no effect."""
    with pytest.raises(ValidationError):
        ParentalLeaveAccrual(
            kinds=(), accrues_from=date(2027, 12, 1), provenance=_PROVENANCE
        )


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (ExtraMonthKind.THIRTEENTH, frozenset()),
        (ExtraMonthKind.FOURTEENTH, frozenset({date(2026, 1, 12)})),
    ],
)
def test_own_days_apply_the_agreement_clause_to_the_requested_extra_month(
    kind: ExtraMonthKind, expected: frozenset[date]
) -> None:
    """Before the cutoff, a full day of leave costs only the fourteenth accrual."""
    day = date(2026, 1, 12)
    worker = replace(commercio_l4(), ccnl_id="turismo-federalberghi")
    request = period(
        worker, 1, facts=PeriodFacts(events=(_parental(day, day),))
    ).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    schedule = standard_calendar(ctx.contract.ccnl, day.year, day)
    extra = next(extra for extra in schedule.extra_months if extra.kind == kind)

    assert own_days(ctx, extra) == expected


def test_the_days_of_the_earlier_months_are_added() -> None:
    """Each extra month keeps its own, those of two windows and of the run."""
    first, second, third = (date(2026, m, 2) for m in (3, 4, 5))
    fourteenth, thirteenth = ExtraMonthKind.FOURTEENTH, ExtraMonthKind.THIRTEENTH
    windows = (
        _window(thirteenth, 2026, ()),
        _window(fourteenth, 2026, (first,)),
        _window(fourteenth, 2027, (second,)),
    )
    own = {fourteenth: frozenset({third})}

    assert with_recorded(own, windows) == {
        thirteenth: frozenset(),
        fourteenth: frozenset({first, second, third}),
    }
    assert with_recorded({}, windows[1:2]) == {fourteenth: frozenset({first})}
    assert with_recorded(own, ()) == own


def _window(
    kind: ExtraMonthKind, year: int, days: tuple[date, ...]
) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        kind=kind,
        payment_year=year,
        through=date(2026, 4, 30),
        matured=Decimal(4),
        kind_non_accruing_days=days,
    )
