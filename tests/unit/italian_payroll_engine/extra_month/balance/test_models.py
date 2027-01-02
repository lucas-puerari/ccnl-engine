"""The ratei of an extra-month window carried in the state, validated."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.inputs import ImportedRatei
from italian_payroll_engine.extra_month.balance.models import (
    ExtraMonthWindow,
    absences_unknown,
    prior_weight,
    window_days,
    window_scale,
    windows_known_from,
)
from italian_payroll_engine.extra_month.balance.rules import with_window_balance
from italian_payroll_engine.extra_month.balance.weight.rules import (
    liquidated_weight,
    net_scale,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule
from italian_payroll_engine.run.models import PayrollRunId, RunKind

_DEC = date(2026, 12, 31)


def _window(**changes: object) -> ExtraMonthWindow:
    fields: dict[str, object] = {
        "kind": ExtraMonthKind.FOURTEENTH,
        "payment_year": 2027,
        "through": _DEC,
        "matured": Decimal(5),
    }
    return ExtraMonthWindow(**{**fields, **changes})  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("matured", "liquidated"),
    [(Decimal(13), Decimal(0)), (Decimal(5), Decimal(6)), (Decimal(5), Decimal(-1))],
)
def test_ratei_stay_between_zero_and_twelve(
    matured: Decimal, liquidated: Decimal
) -> None:
    """0 <= liquidated <= matured <= 12."""
    with pytest.raises(InvalidInputError, match="liquidated <= matured") as error:
        _window(matured=matured, liquidated=liquidated)
    assert (error.value.field, error.value.feature) == (
        "ExtraMonthWindow",
        "accrual_state",
    )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"non_accruing_days": None}, "ExtraMonthWindow.non_accruing_days"),
        ({"non_accruing_days": ("bad",)}, "ExtraMonthWindow.non_accruing_days[0]"),
    ],
)
def test_invalid_day_collections_report_the_field(
    changes: dict[str, object], field: str
) -> None:
    """Invalid day collections identify their field and feature."""
    with pytest.raises(InvalidInputError) as error:
        _window(**changes)
    assert (error.value.field, error.value.feature) == (field, "accrual_state")


def test_the_bounds_are_valid() -> None:
    """Nothing matured, or twelve all paid."""
    assert _window(matured=Decimal(0)).liquidated == 0
    assert _window(matured=Decimal(12), liquidated=Decimal(12)).matured == 12


@pytest.mark.parametrize("name", ["non_accruing_days", "unknown_days"])
@pytest.mark.parametrize(
    "days",
    [
        (date(2026, 8, 2), date(2026, 8, 1)),
        (date(2026, 8, 1), date(2026, 8, 1)),
        (date(2027, 1, 1),),
    ],
    ids=["unordered", "repeated", "after-through"],
)
def test_days_are_ordered_and_up_to_through(name: str, days: tuple[date, ...]) -> None:
    """A list of days in order, none after the day the record counts."""
    with pytest.raises(InvalidInputError, match=name) as error:
        _window(**{name: days})
    assert (error.value.field, error.value.feature) == (
        f"ExtraMonthWindow.{name}",
        "accrual_state",
    )


def test_through_is_a_date() -> None:
    """The day the record counts is a date."""
    with pytest.raises(InvalidInputError) as error:
        _window(through="2026-12-31")
    assert (error.value.field, error.value.feature) == (
        "ExtraMonthWindow.through",
        "accrual_state",
    )


def test_a_state_holds_one_window_per_extra_month_and_year() -> None:
    """Two windows of the quattordicesima of 2027 are one too many."""
    with pytest.raises(InvalidInputError, match="one window per extra month") as error:
        EmploymentAccrualState(extra_month_windows=(_window(), _window()))
    assert (error.value.field, error.value.feature) == (
        "EmploymentAccrualState.extra_month_windows",
        "accrual_state",
    )
    state = EmploymentAccrualState(
        extra_month_windows=(_window(), _window(kind=ExtraMonthKind.THIRTEENTH))
    )
    assert len(state.extra_month_windows) == 2


@pytest.mark.parametrize(
    ("windows", "field"),
    [
        (None, "EmploymentAccrualState.extra_month_windows"),
        (("bad",), "EmploymentAccrualState.extra_month_windows[0]"),
    ],
)
def test_invalid_window_collections_report_the_field(
    windows: object, field: str
) -> None:
    """Invalid window collections identify their field and feature."""
    with pytest.raises(InvalidInputError) as error:
        EmploymentAccrualState(extra_month_windows=windows)  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (field, "accrual_state")


def test_the_known_from_day_is_a_date() -> None:
    """The first day the windows record every absence of."""
    with pytest.raises(InvalidInputError, match="known_from") as error:
        EmploymentAccrualState(extra_month_windows_known_from="2026-02-01")  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (
        "EmploymentAccrualState.extra_month_windows_known_from",
        "accrual_state",
    )
    known = EmploymentAccrualState(extra_month_windows_known_from=date(2026, 2, 1))
    assert known.extra_month_windows_known_from == date(2026, 2, 1)


def test_window_days_unites_the_windows() -> None:
    """The days of every window, by kind of day."""
    first = _window(non_accruing_days=(date(2026, 8, 1),))
    second = _window(
        kind=ExtraMonthKind.THIRTEENTH,
        payment_year=2026,
        non_accruing_days=(date(2026, 8, 2),),
        unknown_days=(date(2026, 9, 1),),
    )
    assert window_days((first, second)) == (
        frozenset({date(2026, 8, 1), date(2026, 8, 2)}),
        frozenset({date(2026, 9, 1)}),
    )
    assert window_days(()) == (frozenset(), frozenset())


def test_windows_are_known_from_the_month_after_the_last_run() -> None:
    """June closed: July; December closed: January; nothing closed: always."""
    june = (
        PayrollRunId(2026, 1, RunKind.REGULAR),
        PayrollRunId(2026, 6, RunKind.REGULAR),
    )
    assert windows_known_from(june) == date(2026, 7, 1)
    assert windows_known_from((PayrollRunId(2026, 12, RunKind.REGULAR),)) == date(
        2027, 1, 1
    )
    assert windows_known_from(()) is None


def _fourteenth(**window: object) -> ExtraMonthAccrual:
    """Hired 1 July 2025: twelve twelfths of the June 2026 quattordicesima.

    Returns:
        The accrual, net of ``window`` when one is given.
    """
    accrual = ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.FOURTEENTH, 6, Decimal(1)),
        2026,
        EmploymentPeriod(date(2025, 7, 1)),
    )
    if not window:
        return accrual
    fields: dict[str, object] = {
        "kind": ExtraMonthKind.FOURTEENTH,
        "payment_year": 2026,
        "through": date(2026, 3, 31),
        "matured": Decimal(9),
    }
    return with_window_balance(accrual, (ExtraMonthWindow(**{**fields, **window}),))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("month", "windows", "known_from", "expected"),
    [
        (6, (), None, False),
        (5, (), None, True),
        (5, (_window(days_known=False),), None, True),
        (5, (_window(),), date(2025, 7, 2), True),
        (5, (_window(),), date(2025, 7, 1), False),
        (5, (_window(),), None, False),
    ],
)
def test_absences_unknown_for_closed_months(
    month: int,
    windows: tuple[ExtraMonthWindow, ...],
    known_from: date | None,
    expected: bool,
) -> None:
    """Only earlier closed months with incomplete window history are unknown."""
    state = EmploymentAccrualState(
        competence_runs=(PayrollRunId(2026, month, RunKind.REGULAR),),
        extra_month_windows=windows,
        extra_month_windows_known_from=known_from,
    )
    assert absences_unknown(state, (_fourteenth(),), date(2026, 6, 15)) is expected


def test_an_imported_window_replaces_the_months_to_its_day() -> None:
    """Imported: eight of the nine months to March matured; twelve less one."""
    assert _fourteenth().accrued == 12
    assert _fourteenth(matured=Decimal(8), days_known=False).accrued == 11
    assert _fourteenth(matured=Decimal(9), days_known=False).accrued == 12


def test_the_part_already_paid_leaves_the_residual() -> None:
    """Three twelfths advanced by the previous provider: nine are due."""
    assert _fourteenth(matured=Decimal(9), liquidated=Decimal(3)).accrued == 9
    assert (
        _fourteenth(matured=Decimal(8), liquidated=Decimal(3), days_known=False).accrued
        == 8
    )


def test_a_recorded_window_keeps_the_rule_count() -> None:
    """A window the engine recorded only takes out what it paid."""
    assert _fourteenth(matured=Decimal(4)).accrued == 12
    other_year = _fourteenth(payment_year=2027, matured=Decimal(1), days_known=False)
    assert other_year.accrued == 12


def _weighted(weighted: Decimal | None) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        kind=ExtraMonthKind.FOURTEENTH,
        payment_year=2027,
        through=_DEC,
        matured=Decimal(6),
        weighted=weighted,
    )


def test_a_weight_above_the_matured_ratei_is_rejected() -> None:
    """Each rateo weighs at most one: a part-time ratio never exceeds one."""
    with pytest.raises(InvalidInputError, match="weighted") as error:
        _weighted(Decimal(7))
    assert (error.value.field, error.value.feature) == (
        "ExtraMonthWindow.weighted",
        "accrual_state",
    )


def test_the_window_scale_pays_each_rateo_at_its_hours() -> None:
    """Six ratei weighing 3 at half time pay as six at half time; else one."""
    windows = (_weighted(Decimal(3)),)
    kind = ExtraMonthKind.FOURTEENTH
    six = Decimal(6)

    assert window_scale(windows, kind, 2027, Decimal("0.5"), six) == Decimal(1)
    assert window_scale(windows, kind, 2027, Decimal(1), six) == Decimal("0.5")
    assert window_scale(windows, kind, 2026, Decimal(1), six) == Decimal(1)
    assert window_scale((_weighted(None),), kind, 2027, Decimal(1), six) == 1
    assert window_scale(windows, kind, 2027, Decimal(1), Decimal(0)) == 1
    assert window_scale(windows, kind, 2027, Decimal(0), six) == 1
    other = replace(windows[0], payment_year=2026)
    assert window_scale((other, *windows), kind, 2027, Decimal(1), six) == Decimal(
        "0.5"
    )


def test_the_ratei_beyond_the_window_weigh_the_run_s_hours() -> None:
    """Six ratei weighing 3, a seventh at half time: 3.5 over 7 x 0.5."""
    windows = (_weighted(Decimal(3)),)
    kind = ExtraMonthKind.FOURTEENTH

    scale = window_scale(windows, kind, 2027, Decimal("0.5"), Decimal(7))
    assert scale == Decimal("3.5") / (Decimal(7) * Decimal("0.5"))
    assert window_scale(windows, kind, 2027, Decimal(1), Decimal(5)) == Decimal("0.6")


def test_the_prior_weight_comes_from_the_opening_state() -> None:
    """The window of the kind and year with its weight; none otherwise."""
    state = PeriodState.zero()
    accrual = EmploymentAccrualState(extra_month_windows=(_weighted(Decimal(3)),))
    opened = PeriodState(accrual=accrual, cash=state.cash)
    kind = ExtraMonthKind.FOURTEENTH

    assert prior_weight(opened, kind, 2027) == (_DEC, Decimal(3))
    assert prior_weight(opened, kind, 2026) is None
    assert prior_weight(None, kind, 2027) is None


def _weights(weighted: str | None, unweighted: str) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        kind=ExtraMonthKind.FOURTEENTH,
        payment_year=2026,
        through=date(2026, 5, 31),
        matured=Decimal(5),
        weighted=None if weighted is None else Decimal(weighted),
        unweighted=Decimal(unweighted),
    )


def test_the_ratei_of_unknown_weight_fit_beside_the_known_ones() -> None:
    """``unweighted`` is 0 to ``matured`` less ``weighted``."""
    assert _weights("1.5", "3").unweighted == Decimal(3)
    assert _weights(None, "5").unweighted == Decimal(5)
    for weighted, unweighted in (("2.5", "3"), (None, "6"), ("0", "-1")):
        with pytest.raises(InvalidInputError, match="unweighted") as error:
            _weights(weighted, unweighted)
        assert (error.value.field, error.value.feature) == (
            "ExtraMonthWindow.unweighted",
            "accrual_state",
        )


def test_an_import_without_a_weight_records_its_ratei_as_unweighted() -> None:
    """``ImportedRatei.weighted`` ``None``: known weight 0, the ratei unweighted."""
    kind = ExtraMonthKind.FOURTEENTH
    unknown = ImportedRatei(kind, 2026, date(2026, 3, 31), Decimal(3)).window()
    known = ImportedRatei(
        kind, 2026, date(2026, 3, 31), Decimal(3), weighted=Decimal("1.5")
    ).window()

    assert (unknown.weighted, unknown.unweighted) == (Decimal(0), Decimal(3))
    assert (known.weighted, known.unweighted) == (Decimal("1.5"), Decimal(0))


def test_the_unknown_ratei_weigh_the_hours_of_the_paying_run() -> None:
    """3 unknown and 2 known at 1.5: at half time 1.5 + 1.5 = 3 of 5 ratei."""
    window = _weights("1.5", "3")
    state = PeriodState(accrual=EmploymentAccrualState(extra_month_windows=(window,)))

    assert prior_weight(state, ExtraMonthKind.FOURTEENTH, 2026, Decimal("0.5")) == (
        date(2026, 5, 31),
        Decimal(3),
    )
    assert prior_weight(state, ExtraMonthKind.FOURTEENTH, 2026) == (
        date(2026, 5, 31),
        Decimal("4.5"),
    )
    scale = window_scale(
        (window,), ExtraMonthKind.FOURTEENTH, 2026, Decimal("0.5"), Decimal(6)
    )
    # One rateo beyond the window, June, at the run's half time too.
    assert scale == (Decimal("1.5") + (3 + 1) * Decimal("0.5")) / (6 * Decimal("0.5"))


def test_the_liquidated_weight_comes_out_with_its_ratei() -> None:
    """Six ratei weighing 5 at half time, one paid at weight 1: 4 over 5 left."""
    window = replace(
        _weights("5", "0"),
        matured=Decimal(6),
        liquidated=Decimal(1),
        liquidated_weighted=Decimal(1),
    )
    half = Decimal("0.5")

    assert window_scale(
        (window,), ExtraMonthKind.FOURTEENTH, 2026, half, Decimal(6)
    ) == Decimal(4) / (5 * half)
    assert liquidated_weight(window, half) == Decimal(1)
    assert net_scale(Decimal(5) / 3, Decimal(6), window, half) == Decimal(4) / (
        5 * half
    )
    unknown = replace(
        window, weighted=Decimal(0), unweighted=Decimal(6), liquidated_weighted=None
    )
    assert liquidated_weight(unknown, half) == half
    mixed = replace(window, liquidated_weighted=None)
    assert liquidated_weight(mixed, half) is None
    assert net_scale(Decimal(2), Decimal(6), mixed, half) == Decimal(2)
    assert liquidated_weight(replace(window, liquidated=Decimal(0)), half) is None
    assert net_scale(Decimal(2), Decimal(6), None, half) == Decimal(2)
