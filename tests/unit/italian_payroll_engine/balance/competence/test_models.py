"""Tests for the competence state: each run closes once, in order per year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

_FIELD = "EmploymentAccrualState.competence_runs"


def _state(*texts: str) -> EmploymentAccrualState:
    return EmploymentAccrualState(
        competence_runs=tuple(PayrollRunId.parse(t) for t in texts)
    )


def _full_year(year: int) -> tuple[str, ...]:
    months = [f"{year}-{m:02d}-regular" for m in range(1, 13)]
    return (*months[:6], f"{year}-06-fourteenth", *months[6:], f"{year}-12-thirteenth")


class TestEmploymentAccrualState:
    """Competence runs across the employment."""

    def test_counts_the_months_of_each_competence_year(self) -> None:
        """Two full years: twelve regular months and two extra months each."""
        state = _state(*_full_year(2026), *_full_year(2027))

        for year in (2026, 2027):
            assert state.regular_months(year) == 12
            assert [str(r) for r in state.extra_months_paid(year)] == [
                f"{year}-06-fourteenth",
                f"{year}-12-thirteenth",
            ]
        assert state.runs_of(2028) == ()

    def test_late_december_follows_the_next_january(self) -> None:
        """Different competence years are not ordered against each other."""
        state = _state("2027-01-regular", "2026-12-regular", "2027-02-regular")

        assert state.regular_months(2026) == 1
        assert state.regular_months(2027) == 2

    def test_a_thirteenth_regular_month_cannot_close(self) -> None:
        """A competence year has at most twelve regular months."""
        state = _state(*_full_year(2026))

        with pytest.raises(InvalidInputError, match="already closed") as info:
            state.after(PayrollRunId.parse("2026-12-regular"))

        assert info.value.field == _FIELD

    def test_rejects_a_regular_month_out_of_order_in_its_year(self) -> None:
        """February cannot close after March."""
        with pytest.raises(InvalidInputError, match="out of order"):
            _state("2026-03-regular", "2026-02-regular")

    @pytest.mark.parametrize(
        "runs",
        [
            ("2026-12-thirteenth", "2026-12-regular"),
            ("2026-07-fourteenth", "2026-07-regular"),
            ("2026-08-regular", "2026-06-fourteenth"),
        ],
        ids=["december after the tredicesima", "july after the 14th", "late 14th"],
    )
    def test_extra_months_are_not_ordered_against_regular_months(
        self, runs: tuple[str, ...]
    ) -> None:
        """An employer paying in arrears closes extra months independently."""
        state = _state(*runs)

        assert len(state.competence_runs) == 2

    @pytest.mark.parametrize("run", ["2026-05-regular", "2026-12-thirteenth"])
    def test_nothing_closes_after_the_termination_run(self, run: str) -> None:
        """The termination run ended the employment: a rehire opens anew.

        The error names the termination run and the remedy, not an order of
        months the caller did not break.
        """
        state = _state("2026-04-regular", "2026-04-termination")

        with pytest.raises(InvalidInputError) as info:
            state.check_next_run(PayrollRunId.parse(run))
        message = str(info.value)
        assert "termination run '2026-04-termination' ended the employment" in message
        assert "PeriodState.zero()" in message
        assert "out of order" not in message
        assert info.value.field == _FIELD
        state.check_next_run(PayrollRunId.parse("2026-04-adjustment"))

    def test_a_termination_closes_its_competence_year_only(self) -> None:
        """A run of the next competence year is not ordered against it."""
        state = _state("2026-12-regular", "2026-12-termination")

        state.check_next_run(PayrollRunId.parse("2027-01-regular"))

    def test_adjustment_runs_are_not_ordered(self) -> None:
        """A correction of March closes after May."""
        state = _state("2026-05-regular", "2026-03-adjustment")

        assert len(state.competence_runs) == 2

    def test_second_adjustment_of_a_month_closes_once(self) -> None:
        """A second correction of a month is a new run; repeating it is not."""
        state = _state("2026-12-regular", "2026-12-adjustment")

        state.check_next_run(PayrollRunId.parse("2026-12-adjustment-2"))
        with pytest.raises(InvalidInputError, match="already closed"):
            state.after(PayrollRunId.parse("2026-12-adjustment-2")).check_next_run(
                PayrollRunId.parse("2026-12-adjustment-2")
            )

    def test_check_next_run(self) -> None:
        """The rules apply to the next run before it is computed."""
        state = _state("2026-03-regular")

        state.check_next_run(PayrollRunId.parse("2026-04-regular"))
        with pytest.raises(InvalidInputError, match="out of order"):
            state.check_next_run(PayrollRunId.parse("2026-02-regular"))

    def test_after_appends_the_run(self) -> None:
        """Closing a run returns a new state with it last."""
        run = PayrollRunId.parse("2026-01-regular")

        assert EmploymentAccrualState().after(run).competence_runs == (run,)

    @pytest.mark.parametrize("runs", [("2026-01-regular",), "2026-01-regular"])
    def test_rejects_elements_that_are_not_run_ids(self, runs: object) -> None:
        """Each element is a PayrollRunId."""
        with pytest.raises(InvalidInputError):
            EmploymentAccrualState(competence_runs=runs)  # type: ignore[arg-type]


class TestInpsBases:
    """The INPS base toward the massimale, per competence year."""

    def test_a_run_adds_its_base_to_its_competence_year(self) -> None:
        """December 2026 adds to 2026 even after January 2027."""
        state = (
            EmploymentAccrualState()
            .after(PayrollRunId.parse("2027-01-regular"), Decimal(10))
            .after(PayrollRunId.parse("2026-12-regular"), Decimal(20))
        )

        assert [b.year for b in state.inps_bases] == [2026, 2027]
        assert state.inps_base(2026).own == Decimal(20)
        assert state.inps_base(2025) == InpsBaseYtd(2025)

    @pytest.mark.parametrize("years", [(2027, 2026), (2026, 2026)])
    def test_rejects_bases_out_of_year_order(self, years: tuple[int, int]) -> None:
        """One base per year, in year order."""
        bases = tuple(InpsBaseYtd(y) for y in years)
        with pytest.raises(InvalidInputError, match="one base per year") as info:
            EmploymentAccrualState(inps_bases=bases)

        assert info.value.field == "EmploymentAccrualState.inps_bases"

    def test_an_extra_month_closes_once_whatever_its_month(self) -> None:
        """The quattordicesima of 2026 paid in July is the one of June."""
        state = _state("2026-06-fourteenth")

        with pytest.raises(InvalidInputError, match="already closed as"):
            state.check_next_run(PayrollRunId.parse("2026-07-fourteenth"))


class TestTfrQuotas:
    """The TFR accrued with the employer, per competence year."""

    def test_a_run_adds_its_quota_to_its_competence_year(self) -> None:
        """December 2026 adds to 2026 even after January 2027."""
        state = (
            EmploymentAccrualState()
            .after(PayrollRunId.parse("2027-01-regular"), tfr_quota=Decimal(10))
            .after(PayrollRunId.parse("2026-12-regular"), tfr_quota=Decimal(20))
            .after(PayrollRunId.parse("2026-12-thirteenth"), tfr_quota=Decimal(5))
        )

        assert state.tfr_quotas == (
            TfrQuotaYtd(2026, Decimal(25)),
            TfrQuotaYtd(2027, Decimal(10)),
        )
        assert state.tfr_quota(2025) == TfrQuotaYtd(2025)

    def test_quotas_are_unknown_before_the_year_they_are_known_from(self) -> None:
        """Balances imported in 2026 without quotas know those of 2027."""
        state = (
            EmploymentAccrualState(tfr_quotas_known_from=2027)
            .after(PayrollRunId.parse("2026-12-regular"), tfr_quota=Decimal(10))
            .after(PayrollRunId.parse("2027-01-regular"), tfr_quota=Decimal(20))
        )

        assert state.tfr_quota(2026) is None
        assert state.tfr_quota(2027) == TfrQuotaYtd(2027, Decimal(20))

    @pytest.mark.parametrize("years", [(2027, 2026), (2026, 2026)])
    def test_rejects_quotas_out_of_year_order(self, years: tuple[int, int]) -> None:
        """One quota per year, in year order."""
        quotas = tuple(TfrQuotaYtd(y) for y in years)
        with pytest.raises(InvalidInputError, match="one quota per year") as info:
            EmploymentAccrualState(tfr_quotas=quotas)

        assert info.value.field == "EmploymentAccrualState.tfr_quotas"


class TestSicknessEpisodes:
    """Recorded sickness episodes have distinct ids, in start order."""

    def test_rejects_repeated_or_unordered_episodes(self) -> None:
        """Two records of one id, or a later episode first, are rejected."""
        first = SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 11))
        second = SicknessEpisode("b", date(2026, 3, 2), date(2026, 3, 4))
        for episodes in ((first, first), (second, first)):
            with pytest.raises(InvalidInputError, match="distinct ids"):
                EmploymentAccrualState(sickness_episodes=episodes)
        state = EmploymentAccrualState(sickness_episodes=[first, second])  # type: ignore[arg-type]
        assert state.sickness_episodes == (first, second)

    def test_a_run_keeps_the_first_known_day(self) -> None:
        """The day the history is known from does not move with the runs."""
        state = EmploymentAccrualState(sickness_known_from=date(2026, 1, 1))
        after = state.after(PayrollRunId(2026, 3, RunKind.REGULAR))
        assert after.sickness_known_from == date(2026, 1, 1)
        rebased = state.with_inps_base(InpsBaseYtd(2026, other_employers=Decimal(0)))
        assert rebased.sickness_known_from == date(2026, 1, 1)
        with pytest.raises(InvalidInputError, match="sickness_known_from"):
            EmploymentAccrualState(sickness_known_from="2026-01-01")  # type: ignore[arg-type]


class TestEntryAbsenceDays:
    """Days out of effective service recorded on an entry level."""

    def test_after_replaces_or_keeps_the_days(self) -> None:
        """``None`` keeps the recorded days, a tuple replaces them."""
        run = PayrollRunId.parse("2026-01-regular")
        days = (date(2026, 1, 5), date(2026, 1, 6))
        hours = ((date(2026, 1, 7), Decimal(2)),)
        state = EmploymentAccrualState().after(run, entry_absences=(days, hours))

        assert (state.entry_absence_days, state.entry_absence_hours) == (days, hours)
        later = state.after(PayrollRunId.parse("2026-02-regular"))
        assert (later.entry_absence_days, later.entry_absence_hours) == (days, hours)

    @pytest.mark.parametrize(
        "days",
        [
            (date(2026, 1, 6), date(2026, 1, 5)),
            (date(2026, 1, 5), date(2026, 1, 5)),
        ],
    )
    def test_rejects_days_out_of_order_or_repeated(
        self, days: tuple[date, ...]
    ) -> None:
        """The days are distinct, in day order."""
        with pytest.raises(InvalidInputError, match="distinct days, in day order"):
            EmploymentAccrualState(entry_absence_days=days)

    def test_rejects_an_item_that_is_not_a_day(self) -> None:
        """Each item is a date."""
        with pytest.raises(InvalidInputError, match="entry_absence_days"):
            EmploymentAccrualState(entry_absence_days=("2026-01-05",))  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "hours",
        [
            ((date(2026, 1, 6), Decimal(1)), (date(2026, 1, 5), Decimal(1))),
            ((date(2026, 1, 5), Decimal(1)), (date(2026, 1, 5), Decimal(2))),
        ],
    )
    def test_rejects_hours_out_of_order_or_repeated(
        self, hours: tuple[tuple[date, Decimal], ...]
    ) -> None:
        """The days of the hours are distinct, in day order."""
        with pytest.raises(InvalidInputError, match="distinct days, in day order"):
            EmploymentAccrualState(entry_absence_hours=hours)

    @pytest.mark.parametrize(
        "pair",
        [
            (date(2026, 1, 5), Decimal(0)),
            (date(2026, 1, 5), 2),
            ("2026-01-05", Decimal(2)),
            (date(2026, 1, 5),),
            "x",
        ],
    )
    def test_rejects_an_hours_item_that_is_not_a_pair(self, pair: object) -> None:
        """Each item is a day with positive decimal hours."""
        with pytest.raises(InvalidInputError, match="positive hours"):
            EmploymentAccrualState(entry_absence_hours=(pair,))  # type: ignore[arg-type]

    def test_accepts_a_list_pair(self) -> None:
        """A pair given as a list is kept as a tuple."""
        state = EmploymentAccrualState(
            entry_absence_hours=([date(2026, 1, 5), Decimal(2)],)  # type: ignore[arg-type]
        )
        assert state.entry_absence_hours == ((date(2026, 1, 5), Decimal(2)),)


_MARCH = (date(2026, 3, 2), date(2026, 3, 6))
_APRIL = (date(2026, 4, 1), date(2026, 4, 3))


@pytest.mark.parametrize(
    "spans",
    [
        ((date(2026, 3, 6), date(2026, 3, 2)),),
        ((date(2026, 3, 2),),),
        (("2026-03-02", "2026-03-06"),),
        (_APRIL, _MARCH),
        (_MARCH, _MARCH),
    ],
)
@pytest.mark.parametrize("field", ["ferie_spans", "injury_spans"])
def test_the_absence_spans_are_valid_and_in_order(
    field: str, spans: tuple[tuple[object, ...], ...]
) -> None:
    """A span is two days in order; the spans are distinct, in day order."""
    with pytest.raises(InvalidInputError) as info:
        EmploymentAccrualState(**{field: spans})  # type: ignore[arg-type]

    assert str(info.value.field).startswith(f"EmploymentAccrualState.{field}")


def test_valid_absence_spans_are_kept() -> None:
    """Two distinct spans in day order stay as stated."""
    state = EmploymentAccrualState(ferie_spans=(_MARCH, _APRIL))

    assert state.ferie_spans == (_MARCH, _APRIL)


_RUNS = tuple(
    PayrollRunId.parse(text)
    for text in (
        "2026-01-regular",
        "2026-02-regular",
        "2026-03-regular",
        "2026-06-fourteenth",
        "2026-12-thirteenth",
        "2027-01-regular",
    )
)


def test_the_regular_months_and_extra_months_of_a_year_are_told_apart() -> None:
    """Three months closed in 2026, and the fourteenth and thirteenth paid."""
    state = EmploymentAccrualState(competence_runs=_RUNS)

    assert state.regular_months(2026) == 3
    assert state.extra_months_paid(2026) == _RUNS[3:5]


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(
                EmploymentAccrualState,
                inps_bases=(InpsBaseYtd(2027), InpsBaseYtd(2026)),
            ),
            ("inps_bases must hold one base per year, in year order; got [2027, 2026]"),
            "EmploymentAccrualState.inps_bases",
        ),
        (
            partial(
                EmploymentAccrualState,
                entry_absence_days=(date(2026, 1, 2), date(2026, 1, 2)),
            ),
            "entry_absence_days must be distinct days, in day order",
            "EmploymentAccrualState.entry_absence_days",
        ),
    ],
)
def test_records_out_of_order_or_repeated_are_refused(
    build: Callable[[], object], message: str, field: str
) -> None:
    """The error names the record of the state."""
    assert_refused(build, message, field, "accrual_state")


@pytest.mark.parametrize(
    ("field", "values"),
    [
        ("competence_runs", [PayrollRunId.parse("2026-01-regular")]),
        ("inps_bases", [InpsBaseYtd(2026)]),
        ("tfr_quotas", [TfrQuotaYtd(2026)]),
        ("entry_absence_days", [date(2026, 1, 5)]),
        ("extra_month_windows", []),
    ],
)
def test_collections_are_normalized_to_tuples(field: str, values: list[object]) -> None:
    """Accepted lists become immutable tuples on the state."""
    state = EmploymentAccrualState(**{field: values})  # type: ignore[arg-type]

    assert getattr(state, field) == tuple(values)
    assert isinstance(getattr(state, field), tuple)


def test_rejects_an_invalid_first_known_tfr_year() -> None:
    """The first complete quota year must be a plausible year."""
    with pytest.raises(InvalidInputError) as info:
        EmploymentAccrualState(tfr_quotas_known_from=1969)

    assert info.value.field == "EmploymentAccrualState.tfr_quotas_known_from"


@pytest.mark.parametrize(
    ("field", "value", "expected_field"),
    [
        ("competence_runs", ("bad",), "EmploymentAccrualState.competence_runs"),
        ("inps_bases", ("bad",), "EmploymentAccrualState.inps_bases"),
        (
            "entry_absence_hours",
            ((date(2026, 1, 1), Decimal(0)),),
            "EmploymentAccrualState.entry_absence_hours",
        ),
        ("sickness_known_from", "bad", "EmploymentAccrualState.sickness_known_from"),
        ("leave", "bad", "EmploymentAccrualState.leave"),
        ("extra_month_windows", ("bad",), "EmploymentAccrualState.extra_month_windows"),
    ],
)
def test_invalid_state_fields_report_the_field_and_feature(
    field: str, value: object, expected_field: str
) -> None:
    """Invalid records identify their state field and feature."""
    with pytest.raises(InvalidInputError) as info:
        EmploymentAccrualState(**{field: value})  # type: ignore[arg-type]

    assert str(info.value.field).startswith(expected_field)
    assert info.value.feature == "accrual_state"


def test_after_records_additional_ivs() -> None:
    """The withheld additional IVS belongs to the competence year."""
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), additional_ivs=Decimal("12.34")
    )

    assert state.inps_base(2026).additional_ivs == Decimal("12.34")


def test_after_records_tfr_advances() -> None:
    """An advance paid in the run is retained with that year's quota."""
    advance = TfrAdvancePaid(date(2026, 1, 10), Decimal(100))
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), tfr_advances=(advance,)
    )

    assert state.tfr_quotas == (TfrQuotaYtd(2026, advances=(advance,)),)


def test_after_replaces_sickness_episodes() -> None:
    """A run's processed episodes replace the previous history."""
    episode = SicknessEpisode("a", date(2026, 1, 2), date(2026, 1, 3))
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), sickness_episodes=(episode,)
    )

    assert state.sickness_episodes == (episode,)


def test_after_replaces_leave() -> None:
    """A run's leave account replaces the opening account."""
    leave = LeaveAccount(known=False)
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), leave=leave
    )

    assert state.leave == leave


def test_after_replaces_windows() -> None:
    """A run's open windows replace the opening windows."""
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH, 2026, date(2026, 1, 31), Decimal(1)
    )
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), windows=(window,)
    )

    assert state.extra_month_windows == (window,)


def test_after_replaces_notice_spans() -> None:
    """A run records both ferie and injury spans for later notices."""
    state = EmploymentAccrualState().after(
        PayrollRunId.parse("2026-01-regular"), notice_spans=((_MARCH,), (_APRIL,))
    )

    assert state.ferie_spans == (_MARCH,)
    assert state.injury_spans == (_APRIL,)
