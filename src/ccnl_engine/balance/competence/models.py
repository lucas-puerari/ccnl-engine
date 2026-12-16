"""Competence state of an employment: the runs whose competence is closed.

Competence and cash are two clocks.  A run is the competence of a month or
an extra month and closes once over the whole employment, whatever tax year
pays it; the tax cash state
(:class:`~ccnl_engine.balance.cash.models.TaxCashState`) counts
the payments of one tax year instead.  This state is therefore carried
unchanged across the change of tax year
(:func:`~ccnl_engine.year.tax_year.closing.rules.close_tax_year`):
December 2026 closed in 2026 cannot be paid again in 2027.

The extra-month ratei maturati are counted from the employment dates
(:class:`~ccnl_engine.extra_month.models.ExtraMonthAccrual`); the
ratei liquidati are the extra-month runs closed here.  The INPS base
toward the IVS massimale follows competence too
(:mod:`~ccnl_engine.contribution.base.models`), so it is counted here per
competence year.  The sickness episodes are counted over the employment
too: a waiting period, an INPS band or a CCNL tier depends on the sick days
before the run, whatever tax year paid them; the TFR quotas and the leave
balances too.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal
from typing import final

from ccnl_engine.balance.competence.hours import checked_hours
from ccnl_engine.balance.competence.order import check_next
from ccnl_engine.balance.competence.spans import Span, checked_spans
from ccnl_engine.collection.validators import items_of_type, tuple_of
from ccnl_engine.contribution.base.models import InpsBaseYtd
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.extra_month.balance.models import ExtraMonthWindow, checked_windows
from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.run.models import PayrollRunId, RunKind
from ccnl_engine.severance.provision import models as tfr
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.validators import require_date, require_instance

__all__ = ["EmploymentAccrualState"]

_FEATURE = "accrual_state"
_STATE = "EmploymentAccrualState"
_FIELD = "EmploymentAccrualState.competence_runs"
_BASES = "EmploymentAccrualState.inps_bases"
_SICKNESS = "EmploymentAccrualState.sickness_episodes"
_TFR = "EmploymentAccrualState.tfr_quotas"
_ZERO = Decimal(0)
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def _items[T](value: object, path: str, cls: type[T]) -> tuple[T, ...]:
    return tuple_of(value, path, items_of_type(cls, feature=_FEATURE), feature=_FEATURE)


@final
@dataclass(frozen=True)
class EmploymentAccrualState:
    """Competence runs closed over the employment, in closing order.

    Invariants: a run closes once, so a competence year has at most twelve
    regular months and one run per extra month.  Within one competence year
    the regular months close in month order and nothing closes after the
    termination run.  Extra months and adjustment runs are not ordered
    against the regular months: the ratei of a tredicesima or a
    quattordicesima are counted from the employment dates, not from the
    regular runs closed, so an employer may pay the tredicesima before the
    December salary, or the quattordicesima before a July salary paid in
    August.  The order of the payments themselves is a cash matter, kept by
    :class:`~ccnl_engine.balance.cash.models.TaxCashState`.  Runs
    of different competence years are not ordered against each other: a
    late December of one year may be paid after January of the next.

    Attributes:
        competence_runs: Identifiers of the runs closed, in closing order.
        inps_bases: INPS base toward the massimale of each competence year
            with a base, one per year, in year order.
        sickness_episodes: Sickness episodes the runs processed, each cut at
            its last processed day, in start order.
        sickness_known_from: First day from which :attr:`sickness_episodes`
            list every sick day of the employment; ``None`` when they list
            all of them (a new employment, or an import that states so).
            A CCNL that counts the sickness of several episodes cannot
            count the days before it.
        tfr_quotas: TFR accrued with the employer per competence year.
        tfr_quotas_known_from: First competence year :attr:`tfr_quotas`
            count in full (balances imported without them: the year after
            the import); ``None`` for every year.
        leave: Ferie, ROL and ex festività balances, per bucket and year.
        extra_month_windows: Ratei of each extra-month window still to pay;
            ``extra_month_windows_known_from`` the first day they record every
            absence of, ``None`` for the whole employment.
        entry_absence_days: Days that were not effective service, recorded
            while the worker was paid an entry level counted in months of
            effective service (Portieri C4 1° impiego), in day order; the
            sick days are read from :attr:`sickness_episodes` too;
            ``entry_absence_hours`` the hours of the absences of hours, as
            ``(day, hours)`` pairs in day order.
        ferie_spans: First and last day of the ferie the runs processed, in
            day order, kept for a year: a dismissal notice of a later run
            may not start in them (FIAVET art. 190 c. 4).
        injury_spans: First and last day of the work injuries the runs
            processed, in day order, kept for a year: they defer or suspend
            a notice of a later run as the CCNL says.

    Raises:
        InvalidInputError: When a run id is not a
            :class:`~ccnl_engine.run.models.PayrollRunId`, is
            repeated, is a regular month closing after a later regular month
            of its competence year, or closes after its termination run; or
            when two INPS bases (or TFR quotas) are of one year or unordered.
    """

    competence_runs: tuple[PayrollRunId, ...] = ()
    inps_bases: tuple[InpsBaseYtd, ...] = ()
    sickness_episodes: tuple[SicknessEpisode, ...] = ()
    sickness_known_from: date | None = None
    tfr_quotas: tuple[tfr.TfrQuotaYtd, ...] = ()
    tfr_quotas_known_from: int | None = None
    leave: LeaveAccount = field(default_factory=LeaveAccount)
    extra_month_windows: tuple[ExtraMonthWindow, ...] = ()
    extra_month_windows_known_from: date | None = None
    entry_absence_days: tuple[date, ...] = ()
    entry_absence_hours: tuple[tuple[date, Decimal], ...] = ()
    ferie_spans: tuple[Span, ...] = ()
    injury_spans: tuple[Span, ...] = ()

    def __post_init__(self) -> None:  # noqa: D105
        runs = _items(self.competence_runs, _FIELD, PayrollRunId)
        object.__setattr__(self, "competence_runs", runs)
        for index, run_id in enumerate(runs):
            check_next(runs[:index], run_id)
        bases = _items(self.inps_bases, _BASES, InpsBaseYtd)
        object.__setattr__(self, "inps_bases", bases)
        years = [b.year for b in bases]
        if years != sorted(set(years)):
            msg = f"inps_bases must hold one base per year, in year order; got {years}"
            raise InvalidInputError(msg, field=_BASES, feature=_FEATURE)
        object.__setattr__(self, "sickness_episodes", _episodes(self, _SICKNESS))
        quotas = tfr.checked_quotas(self.tfr_quotas, _TFR, self.tfr_quotas_known_from)
        object.__setattr__(self, "tfr_quotas", quotas)
        require_date(
            self.sickness_known_from,
            "EmploymentAccrualState.sickness_known_from",
            feature=_FEATURE,
            optional=True,
        )
        require_instance(self.leave, LeaveAccount, f"{_STATE}.leave", feature=_FEATURE)
        windows = checked_windows(self, f"{_STATE}.extra_month_windows")
        object.__setattr__(self, "extra_month_windows", windows)
        days = _items(self.entry_absence_days, f"{_STATE}.entry_absence_days", date)
        if list(days) != sorted(set(days)):
            msg = "entry_absence_days must be distinct days, in day order"
            raise InvalidInputError(
                msg, field=f"{_STATE}.entry_absence_days", feature=_FEATURE
            )
        object.__setattr__(self, "entry_absence_days", days)
        hours = checked_hours(self.entry_absence_hours, f"{_STATE}.entry_absence_hours")
        object.__setattr__(self, "entry_absence_hours", hours)
        for name in ("ferie_spans", "injury_spans"):
            spans = checked_spans(getattr(self, name), f"{_STATE}.{name}")
            object.__setattr__(self, name, spans)

    def check_next_run(self, run_id: PayrollRunId) -> None:
        """Check that ``run_id`` can close next.

        A run already closed, a regular month before a closed regular month
        of its competence year, or a run after its termination run raises
        ``InvalidInputError``.
        """
        check_next(self.competence_runs, run_id)

    def after(
        self,
        run_id: PayrollRunId,
        inps_base: Decimal = _ZERO,
        sickness_episodes: tuple[SicknessEpisode, ...] | None = None,
        additional_ivs: Decimal = _ZERO,
        tfr_quota: Decimal = _ZERO,
        leave: LeaveAccount | None = None,
        entry_absences: tuple[tuple[date, ...], tuple[tuple[date, Decimal], ...]]
        | None = None,
        windows: tuple[ExtraMonthWindow, ...] | None = None,
        notice_spans: tuple[tuple[Span, ...], tuple[Span, ...]] | None = None,
    ) -> EmploymentAccrualState:
        """Return the state with ``run_id`` closed and its INPS base added.

        Args:
            run_id: The run closed.
            inps_base: INPS base of the run, added to its competence year
                and month.
            sickness_episodes: Sickness episodes after the run, ``None``
                when the run processed none.
            additional_ivs: Additional 1% IVS the run withheld, added to
                its competence year.
            tfr_quota: TFR the run accrued with the employer, added to its
                competence year.
            leave: Leave account after the run, ``None`` to keep the state's.
            entry_absences: Entry absence days and hours after the run,
                ``None`` to keep the state's.
            windows: Extra-month windows after the run, ``None`` to keep them.
            notice_spans: Ferie and work injury spans after the run,
                ``None`` to keep the state's.

        Returns:
            A new state with ``run_id`` appended; it is validated again.
        """
        ferie, injuries = (
            (self.ferie_spans, self.injury_spans)
            if notice_spans is None
            else notice_spans
        )
        days, hours = (
            (self.entry_absence_days, self.entry_absence_hours)
            if entry_absences is None
            else entry_absences
        )
        return replace(
            self,
            competence_runs=(*self.competence_runs, run_id),
            inps_bases=self._bases_with(
                self.inps_base(run_id.year).plus(
                    inps_base, run_id.month, additional_ivs
                )
            ),
            sickness_episodes=(
                self.sickness_episodes
                if sickness_episodes is None
                else sickness_episodes
            ),
            tfr_quotas=tfr.quotas_with(self.tfr_quotas, run_id.year, tfr_quota),
            leave=self.leave if leave is None else leave,
            extra_month_windows=self.extra_month_windows
            if windows is None
            else windows,
            entry_absence_days=days,
            entry_absence_hours=hours,
            ferie_spans=ferie,
            injury_spans=injuries,
        )

    def tfr_quota(self, year: int) -> tfr.TfrQuotaYtd | None:
        """Return the TFR accrued with the employer in competence year ``year``.

        Returns:
            :func:`~ccnl_engine.severance.provision.models.quota_of` the year.
        """
        return tfr.quota_of(self.tfr_quotas, self.tfr_quotas_known_from, year)

    def with_inps_base(self, base: InpsBaseYtd) -> EmploymentAccrualState:
        """Return the state with ``base`` in place of the base of its year.

        Returns:
            A new state; the runs and the sickness record are unchanged.
        """
        return replace(self, inps_bases=self._bases_with(base))

    def _bases_with(self, base: InpsBaseYtd) -> tuple[InpsBaseYtd, ...]:
        others = [b for b in self.inps_bases if b.year != base.year]
        return tuple(sorted((*others, base), key=lambda b: b.year))

    def inps_base(self, year: int) -> InpsBaseYtd:
        """Return the INPS base of competence year ``year``.

        Returns:
            The base of the year, zero when none is recorded.
        """
        return next((b for b in self.inps_bases if b.year == year), InpsBaseYtd(year))

    def runs_of(self, year: int) -> tuple[PayrollRunId, ...]:
        """Return the closed runs of competence year ``year``.

        Returns:
            The runs of ``year``, in closing order.
        """
        return tuple(r for r in self.competence_runs if r.year == year)

    def regular_months(self, year: int) -> int:
        """Return how many regular months of ``year`` are closed.

        Returns:
            The count, at most 12: a regular run closes once.
        """
        return sum(1 for r in self.runs_of(year) if r.kind is RunKind.REGULAR)

    def extra_months_paid(self, year: int) -> tuple[PayrollRunId, ...]:
        """Return the extra-month runs of ``year`` closed.

        Returns:
            The thirteenth and fourteenth runs of ``year`` closed: the ratei
            liquidati.
        """
        return tuple(r for r in self.runs_of(year) if r.kind in _EXTRA_MONTHS)


def _episodes(state: EmploymentAccrualState, path: str) -> tuple[SicknessEpisode, ...]:
    """Return the validated sickness episodes of ``state``.

    Returns:
        The episodes as a tuple.

    Raises:
        InvalidInputError: When an item is not a sickness episode, two share
            an id or they are out of start order.
    """
    episodes = tuple_of(
        state.sickness_episodes,
        path,
        items_of_type(SicknessEpisode, feature=_FEATURE),
        feature=_FEATURE,
    )
    ids = [e.episode_id for e in episodes]
    starts = [e.started_on for e in episodes]
    if len(set(ids)) != len(ids) or starts != sorted(starts):
        msg = f"sickness episodes must have distinct ids, in start order; got {ids}"
        raise InvalidInputError(msg, field=path, feature=_FEATURE)
    return episodes
