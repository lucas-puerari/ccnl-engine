"""The ratei of each open extra-month window, carried in the state.

An accrual window of the quattordicesima runs from July to June: a year plan
sees only the runs of its competence year, so the months of the window in
the year before come from the closing state of that year.  Each regular or
termination run records, for every window still to be paid, the ratei
matured by the end of its month (``matured``), those already paid
(``liquidated``) and the days of the window that accrue nothing or whose
suspension is not stated, so a later run counts them without asking for
the absences again.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.collection.validators import items_of_type, tuple_of
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.run.models import RunKind
from ccnl_engine.validators import require_date

if TYPE_CHECKING:
    from ccnl_engine.balance.competence.models import EmploymentAccrualState
    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.extra_month.models import ExtraMonthAccrual
    from ccnl_engine.run.models import PayrollRunId

__all__ = [
    "ExtraMonthWindow",
    "absences_unknown",
    "checked_windows",
    "prior_weight",
    "window_days",
    "window_scale",
    "windows_known_from",
    "with_window_balance",
]

_FEATURE = "accrual_state"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class ExtraMonthWindow:
    """The ratei of one extra month and its window, up to a day.

    Attributes:
        kind: Which extra month.
        payment_year: Year the extra month of the window is paid in.
        through: Last day the record counts.
        matured: Ratei maturati of the window by ``through``, 0 to 12.
        liquidated: Ratei of the window already paid, 0 to ``matured``.
        non_accruing_days: Days of the window up to ``through`` that accrue
            nothing (absences that suspend the accrual), in day order.
        unknown_days: Days whose suspension is not stated, in day order.
        days_known: Whether the days are recorded: ``False`` for a window
            imported from another payroll, whose ``matured`` stands for the
            months up to ``through`` and whose days are not known.
        weighted: The ratei of ``matured`` each times the part-time ratio of
            the run that matured it (weekly over full-time hours) and the
            share the CCNL pays for a month a compulsory maternity leave
            alone makes accrue, so a window that spans a change of hours or
            such a leave pays each rateo at its own hours and share;
            ``None`` when not recorded (an import, or a state of an earlier
            schema): the ratei are then paid at the hours of the run.

    Raises:
        InvalidInputError: When a value is out of range or a list of days is
            not in day order.
    """

    kind: ExtraMonthKind
    payment_year: int
    through: date
    matured: Decimal
    liquidated: Decimal = _ZERO
    non_accruing_days: tuple[date, ...] = ()
    unknown_days: tuple[date, ...] = ()
    days_known: bool = True
    weighted: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        path = "ExtraMonthWindow"
        require_date(self.through, f"{path}.through", feature=_FEATURE)
        if self.weighted is not None and not _ZERO <= self.weighted <= self.matured:
            msg = f"weighted ratei must be 0 to matured; got {self.weighted}"
            raise InvalidInputError(msg, field=f"{path}.weighted", feature=_FEATURE)
        if not _ZERO <= self.liquidated <= self.matured <= Decimal(12):
            msg = (
                "the ratei of a window must be 0 <= liquidated <= matured <= 12; "
                f"got {self.liquidated} and {self.matured}"
            )
            raise InvalidInputError(msg, field=path, feature=_FEATURE)
        for name in ("non_accruing_days", "unknown_days"):
            days = tuple_of(
                getattr(self, name),
                f"{path}.{name}",
                items_of_type(date, feature=_FEATURE),
                feature=_FEATURE,
            )
            if list(days) != sorted(set(days)) or (days and days[-1] > self.through):
                msg = f"{name} must be distinct days up to {self.through}, in order"
                raise InvalidInputError(msg, field=f"{path}.{name}", feature=_FEATURE)
            object.__setattr__(self, name, days)


def checked_windows(
    state: EmploymentAccrualState, path: str
) -> tuple[ExtraMonthWindow, ...]:
    """Validate the windows of a state: one per extra month and payment year.

    ``state`` carries ``extra_month_windows`` and the date they are known
    from, ``extra_month_windows_known_from`` (``None`` for every day).

    Returns:
        The windows as a tuple.

    Raises:
        InvalidInputError: When an item is not an :class:`ExtraMonthWindow`
            or two are of the same extra month and payment year, or the
            date they are known from is not a date.
    """
    require_date(
        state.extra_month_windows_known_from,
        f"{path}_known_from",
        feature=_FEATURE,
        optional=True,
    )
    windows = tuple_of(
        state.extra_month_windows,
        path,
        items_of_type(ExtraMonthWindow, feature=_FEATURE),
        feature=_FEATURE,
    )
    keys = [(w.kind, w.payment_year) for w in windows]
    if len(set(keys)) != len(keys):
        msg = "extra_month_windows must hold one window per extra month and year"
        raise InvalidInputError(msg, field=path, feature=_FEATURE)
    return windows


def window_days(
    windows: tuple[ExtraMonthWindow, ...],
) -> tuple[frozenset[date], frozenset[date]]:
    """Return the non-accruing and the unknown days the windows record.

    Returns:
        ``(non_accruing, unknown)``, the union over the windows.
    """
    non_accruing: set[date] = set()
    unknown: set[date] = set()
    for window in windows:
        non_accruing.update(window.non_accruing_days)
        unknown.update(window.unknown_days)
    return frozenset(non_accruing), frozenset(unknown)


def windows_known_from(runs: tuple[PayrollRunId, ...]) -> date | None:
    """Return the first day the windows of a state without them are known.

    A state that closed ``runs`` without recording their windows (an import,
    a state of an earlier schema) does not know the absences of their months.

    Returns:
        The first day of the month after the last month closed, ``None``
        when nothing closed.
    """
    if not runs:
        return None
    year, month = max((r.year, r.month) for r in runs)
    return date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)


def with_window_balance(
    accrual: ExtraMonthAccrual, windows: tuple[ExtraMonthWindow, ...]
) -> ExtraMonthAccrual:
    """Return ``accrual`` net of what the recorded window says.

    An imported window (``days_known`` false) replaces the months the rule
    counts up to its ``through`` day with its ``matured`` ones; any window
    takes out the ratei already ``liquidated``, so only the residual is paid.

    Returns:
        ``accrual`` unchanged without a window of its extra month and year;
        else with its months lowered, never below zero.
    """
    window = next(
        (
            w
            for w in windows
            if w.kind is accrual.kind and w.payment_year == accrual.window.end.year
        ),
        None,
    )
    if window is None:
        return accrual
    delta = window.liquidated
    if not window.days_known and window.through >= accrual.window.start:
        span = replace(accrual.window, end=min(window.through, accrual.window.end))
        counted = accrual.rule.qualifying_months(span) + accrual.rule.day_units(span)
        delta += max(counted - window.matured, Decimal(0))
    total = max(accrual.accrued - delta, Decimal(0))
    months = int(total)
    return replace(accrual, months=months, day_units=total - months)


def absences_unknown(
    accrual: EmploymentAccrualState,
    settlements: tuple[ExtraMonthAccrual, ...],
    ended_on: date,
) -> bool:
    """Whether the absences of months closed before a termination are unknown.

    Returns:
        ``True`` when the run liquidates windows, a regular run of the year
        closed before the month of ``ended_on``, and the state does not
        record the days of those months: no window, a window without its
        days (an import) or windows known only from a month after the
        earliest one liquidated starts.
    """
    if not settlements or not any(
        r.kind is RunKind.REGULAR
        and r.year == ended_on.year
        and r.month < ended_on.month
        for r in accrual.competence_runs
    ):
        return False
    start = min(s.window.start for s in settlements)
    known_from = accrual.extra_month_windows_known_from
    windows = accrual.extra_month_windows
    return (
        not windows
        or not all(w.days_known for w in windows)
        or (known_from is not None and known_from > start)
    )


def prior_weight(
    state: PeriodState | None, kind: ExtraMonthKind, payment_year: int
) -> tuple[date, Decimal] | None:
    """Return the last day recorded and the hours-weighted ratei of a window.

    Returns:
        ``(through, weighted)`` of the window of ``kind`` paid in
        ``payment_year`` that ``state`` (the opening state of a year plan)
        holds; ``None`` without a state, a window or its weight.
    """
    windows = () if state is None else state.accrual.extra_month_windows
    for w in windows:
        if (w.kind, w.payment_year) == (kind, payment_year) and w.weighted is not None:
            return w.through, w.weighted
    return None


def window_scale(
    windows: tuple[ExtraMonthWindow, ...],
    kind: ExtraMonthKind,
    payment_year: int,
    ratio: Decimal,
    accrued: Decimal,
) -> Decimal:
    """Return the factor that pays the ratei of a window at their own hours.

    An extra month paid before the ordinary run of its month closes the
    window counts that month too: the ratei beyond the window's ``through``
    weigh the run's own hours.

    Args:
        windows: The windows of the state the extra-month run opens with.
        kind: The extra month the run pays.
        payment_year: The year it is paid in.
        ratio: The part-time ratio of the run.
        accrued: The ratei the run counts, before the ones already paid
            are taken out.

    Returns:
        The hours-weighted ratei of the window, plus those beyond it at
        ``ratio``, over ``accrued`` times ``ratio``; ``1`` without the
        window, its weight, a rateo or hours.
    """
    for w in windows:
        if (w.kind, w.payment_year) != (kind, payment_year):
            continue
        if w.weighted is None or not accrued or not ratio:
            break
        beyond = max(accrued - w.matured, Decimal(0))
        return (w.weighted + beyond * ratio) / (accrued * ratio)
    return Decimal(1)
