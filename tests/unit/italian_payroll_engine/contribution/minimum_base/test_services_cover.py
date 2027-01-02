"""What the events of a month leave of it to the minimum INPS base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.minimum_base.models import MonthPosition
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import (
    resolve_minimum_base,
)
from italian_payroll_engine.contribution.minimum_base.services import (
    _indemnified,
    _unread,
    run_minimum_base,
)
from italian_payroll_engine.event.facade import (
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkInjuryEvent,
)
from italian_payroll_engine.sector.loaders import load_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(*events: object, missing: tuple[str, ...] = ()) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            proration=SimpleNamespace(span=None, paid_until=None, missing=missing),
            cp=SimpleNamespace(year=2026, month=3),
            request=SimpleNamespace(events=events),
        ),
    )


def _leave(kind: str, start: date, end: date) -> object:
    if kind == "maternity":
        return MaternityLeaveEvent(start, end)
    if kind == "injury":
        return WorkInjuryEvent(start, end)
    return ParentalLeaveEvent(start, end, date(2020, 1, 1), ParentalLeaveTaken(0, 0, 0))


@pytest.mark.parametrize(
    ("kind", "start", "end", "covered"),
    [
        ("maternity", date(2026, 3, 1), date(2026, 3, 31), True),
        ("parental", date(2026, 2, 1), date(2026, 4, 30), True),
        ("maternity", date(2026, 3, 2), date(2026, 3, 31), False),
        ("maternity", date(2026, 3, 1), date(2026, 3, 30), False),
        # The day of the injury is paid by the employer.
        ("injury", date(2026, 2, 28), date(2026, 3, 31), True),
        ("injury", date(2026, 3, 1), date(2026, 3, 31), False),
    ],
)
def test_a_month_an_insurer_covers_on_every_day(
    kind: str, start: date, end: date, *, covered: bool
) -> None:
    """A leave from the first to the last day, an injury from the day before."""
    ctx = _ctx(object(), _leave(kind, start, end))

    assert _indemnified(ctx) is covered


@pytest.mark.parametrize(
    ("worked", "reason"),
    [(True, "INDEMNIFIED_MONTH"), (False, "MONTH_NOT_WORKED")],
)
def test_a_month_without_paid_work_has_no_minimum(*, worked: bool, reason: str) -> None:
    """A month not worked at all comes before its figurative cover."""
    inps = load_year_rules(2026, TaxSector.TERZIARIO, 20).inps
    assert inps is not None
    assert inps.minimum_base is not None
    position = MonthPosition(month_pay=Decimal(100), indemnified=True, worked=worked)

    minimum = resolve_minimum_base(inps.minimum_base, Decimal(100), position)

    assert minimum.reason is MinimumBaseReason[reason]
    assert minimum.minimum is None
    assert minimum.base == Decimal(100)


@pytest.mark.parametrize(
    ("missing", "suspensions", "covers", "reason"),
    [
        (("fact",), 1, (DayCover.NOBODY,), "MONTH_PAY_UNKNOWN"),
        ((), 2, (DayCover.NOBODY,), "DAYS_PAID_BY_NOBODY"),
        ((), 2, (DayCover.INSURER,), "ABSENCE_IN_MONTH"),
        ((), 1, (DayCover.INSURER,), None),
        ((), 0, (), None),
    ],
)
def test_why_the_paid_days_cannot_be_counted(
    missing: tuple[str, ...],
    suspensions: int,
    covers: tuple[DayCover, ...],
    reason: str | None,
) -> None:
    """A pay that cannot be fixed, days nobody pays, a sick pay not computed."""
    expected = None if reason is None else MinimumBaseReason[reason]

    assert _unread(_ctx(missing=missing), suspensions, covers) is expected


def test_rules_without_a_minimum_have_no_base_to_compare() -> None:
    """Domestic work has no INPS rules of this kind."""
    rules = SimpleNamespace(inps=None)
    ctx = cast(
        "RunContext", SimpleNamespace(contract=SimpleNamespace(year_rules=rules))
    )

    assert run_minimum_base(ctx, cast("_EventTotals", None)) is None
