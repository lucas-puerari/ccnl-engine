"""Sickness episode: one illness, its interval and the episode it continues.

An episode is a fact of the medical certificates: the first and last day of
the illness and, for a relapse (*ricaduta*), the episode it continues.  The
engine derives everything else from the CCNL and the INPS rules
(:mod:`~italian_payroll_engine.sickness.day.rules`).

An episode that spans several months is passed, with the same
:attr:`~SicknessEpisode.episode_id` and start, to every regular run whose
month it touches; each run pays the days of its own month.  The runs record
the days they processed in the accrual state, so later episodes see the
earlier ones whatever run computes them.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.sickness.agricultural.inputs import AgriculturalDays
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.validators import validate_episode

__all__ = ["SeriousIllnessKind", "SicknessEpisode", "SicknessHistory"]


@dataclass(frozen=True)
class SicknessEpisode:
    """One sickness episode, a work event of every run whose month it touches.

    Attributes:
        episode_id: Stable identifier of the episode, the same in every run
            (e.g. the protocol number of the first certificate).
        started_on: First day of illness.
        ended_on: Last day of illness on the certificates known so far.  A
            later run may pass a later day when the illness is extended.
        same_episode_certified_on: Date the same-illness classification was
            certified, for an extended single-episode comporto. ``None`` keeps
            the ordinary limit; a certificate after the ordinary limit does not
            qualify.
        certified_until: Last day known when the episode was recorded; ``None``
            for legacy states or caller events. May exceed ``ended_on`` when
            the recorded episode was cut at the end of a run.
        relapse_of: Identifier of the episode this one continues, when the
            certificate marks it as a relapse (*ricaduta*): the days of both
            count as one episode, so no new waiting period applies.
        short_absence_exempt: Whether the CCNL exempts the absence from the
            lower pay of repeated absences (for Federmeccanica: a hospital
            stay or day hospital, sickness during a certified pregnancy, or
            one of the diseases the CCNL lists; for Commercio, Art. 187: a
            hospital stay, day hospital or dialysis, an initial prognosis of
            at least 12 days, the listed diseases, or a pregnancy; for
            Logistica, Art. 54 bis: a first prognosis of at least 7 days, a
            hospital stay, the listed diseases, a start not next to a
            non-working day, a worker the article does not name, or a company
            without the check with the unions, and for a member of a
            cooperative, art. 63 A c. 15: a day hospital or dialysis; for
            Servizi ambientali, art. 43 G c. 3: a serious illness, a
            pregnancy, a hospital stay or day hospital); ``None``
            when not stated.  Read only by a CCNL that reduces short
            absences or the carenza by event, when the reduction could
            apply.
        hospital_stays: Hospital stays within the episode, each its first
            and last day; ``()`` for none, ``None`` when not stated.  Read by
            INPS (``has_dependants``) and by a CCNL that pays stays apart.
        has_dependants: Whether the worker has dependants (*familiari a
            carico*) for INPS, which pays two fifths of the indemnity in the
            stay of one without; ``None`` pays it whole, with a notice.
        dependants: Number of dependants (*persone a carico*) for a CCNL that
            pays more on the reduced days of a worker with several; ``None``
            pays the ordinary rate, with a notice.
        convalescence: Certified continuous convalescences after a hospital
            stay of the episode, each its first and last day, the first the
            day after a stay ends; ``()`` for none, ``None`` when not stated.
            Read by a CCNL that leaves them out of the counts or protects
            accessory pay during convalescence.
        serious_illness: Whether the illness is one the CCNL treats as
            particularly serious (Logistica: INPS circ. 95/2016); ``None``
            when not stated.  Read only by a CCNL with such a treatment.
        serious_illness_kind: A documented condition qualifying for the
            agreement's extended sickness limits (ABI Art. 66 c. 4 or 5, or
            Art. 41 II: a listed grave pathology with current certification,
            certified L. 68/99 disability, or certified life-saving therapy
            related to either condition); ``None`` applies the ordinary rule.
        intensive_support_disability_illness: Whether suitable certification
            establishes both intensive-support disability under art. 3 c. 3
            L. 104/1992 and that this absence is directly attributable to it
            (Studi art. 120 c. 3). None means not established; the ordinary
            treatment applies until documentation is supplied.
        excluded_comporto_days: Dates of day hospital or life-saving therapy
            (Studi), necessary dialysis (ABI) or the therapies of a serious
            illness (Igiene ambientale art. 43 B c. 4), within this episode.
            ``None`` means no such days have been stated.
        periodic_check: Whether the absence is a periodic check of a worker
            who had an invalidating illness (Concia art. 60 B), which a CCNL
            may leave out of the comporto; ``None`` when not stated.
        daily_contributions: Daily contributions of the worker from 1
            January of the year before the episode, every employer counted
            (spettacolo: art. 66 D.L. 73/2021); ``None`` when not stated.
            Read only by an INPS regime with a requirement.
        continuous_work_days_before: Certified continuous days actually worked
            with this employer immediately before the episode, for a supplement.
        prior_inps_days_in_year: Aggregate sickness days counted against the
            INPS cap before the start of this episode in its calendar year,
            when individual records are incomplete. This is a total, not in
            addition to the dated records; those still count for comporto.
        prior_worked_days: Days of work activity of a fixed-term worker in
            the 12 months before the episode, with every employer (D.L.
            463/1983 art. 5 c. 1); ``None`` when not stated.  Read only for
            a fixed-term contract, which pays sickness for no more days.
        inps_base: Pay the INPS share of the sick days is computed on: of
            the month before the illness, or of the last daily contributions
            for a lavoratore dello spettacolo; ``None`` when not stated.
            A relapse without one takes that of the episode it continues.
        waiting_monthly_global_addition: Monthly equivalent of eligible gross
            pay not already reflected in normal pay or contractual averages.
        prior_normal_net_monthly_pay: Normal pay of the month before the illness,
            net of employee contributions, for a contractual historical target.
        inps_recognized: Whether INPS recognized this illness.  ``False``:
            INPS pays no indemnity and the employer pays its own part of the
            CCNL treatment only; ``None`` keeps the INPS indemnity, and an
            employer supplement that requires recognition is not paid.
        contractual_daily_wage_by_year: Contractual daily wage on the rule's
            reference date in each calendar year of the episode; not the
            statutory INPS base. Read only for a reference-date supplement
            and for a CCNL target on it (Cooperative agricole art. 63: the
            national and integrative tabular wage of 1 February of an OTI,
            the provincial salario medio convenzionale of an OTD).
            Supply the wage applicable to this worker: for part-time work,
            supply the contractual reference wage already prorated by the
            worker's reduced-hours ratio (not the full-time profile wage).
            The engine does not prorate this input again.
        agricultural_days: Days of registration in the elenchi of an operaio
            agricolo a tempo determinato, the year before and the current
            one; ``None`` when not stated (INPS then pays up to 180 a year).
        unjustified_absence_hours_before: Hours of unjustified absence,
            subject to disciplinary measures, in the calendar month before
            the illness started; ``None`` when there were none.  Read only by
            a CCNL that reduces its treatment by them (Edilizia ANCE Art. 26:
            1/173 of the treatment for each hour).
        thermal_cure: Whether the absence is a prescribed cycle of thermal
            cures, which the CCNL pays apart (Logistica art. 63 E: 90%).
        missed_check_on: Day of a medical check that did not find the worker
            at home, without a justified reason; read by a CCNL that takes
            the treatment away for it (Edilizia ANCE art. 98), an error for
            another.  The pay of the days of an earlier run is not taken back.
        checked_until: Last day of the illness an earlier check confirmed,
            whose pay is kept; read with ``missed_check_on``.
        wage_guarantee_net: Pay the worker would have had, not ill, for the
            sick days of the month of the run the CCNL pays, while a cassa
            integrazione or a contratto di solidarietà reduced the hours: the
            hours to work and the integrazione salariale, net of the
            contributions of the worker and before the income tax.  The
            engine cannot know of a cassa integrazione by itself: ``None``
            means there was none, and the ordinary sick pay is due.  It is an
            amount of one run: state it anew in each month of the illness.
            Not for a suspension at zero hours, whose integrazione salariale
            takes the place of the INPS indemnity and of the top-up (D.Lgs.
            148/2015 art. 3 c. 7): those days are no episode of the run.  An
            error for a CCNL without such a clause.
        during_notice: Whether the illness started while the worker worked the
            notice of the end of the employment; ``None`` when not stated.
            Read only by a CCNL that pays it apart (Unimatica-Confapi).
        in_wage_guarantee: Whether a cassa integrazione reduces the hours of the
            department on the sick days, read by a CCNL that then owes a share
            of its sick pay (Unionchimica art. 45 B: 80%), an error for
            another.  ``None`` pays the ordinary sick pay, with a notice where
            the CCNL has the clause.  Not for a suspension at zero hours, as
            above.
        medical_visit_hours: Certified hourly appointment stored in the sickness
            history, not a calendar day of illness. Use MedicalVisitEvent to
            calculate an appointment in the current run.

    Raises:
        InvalidInputError: When the identifier is blank, a day is not a
            date, ``short_absence_exempt``, ``in_wage_guarantee`` or
            ``intensive_support_disability_illness`` is not a bool,
            ``prior_worked_days`` is not an int in [0, 366], ``inps_base``
            is not an :class:`InpsSicknessBase` or a
            :class:`SpettacoloSicknessBase`, ``agricultural_days`` is not an
            :class:`AgriculturalDays`,
            ``unjustified_absence_hours_before`` is not a non-negative
            :class:`~decimal.Decimal`, nor ``wage_guarantee_net``,
            ``certified_until`` is not a date or
            precedes ``ended_on``, the episode ends before it starts or
            continues itself.
    """

    episode_id: str
    started_on: date
    ended_on: date
    relapse_of: str | None = None
    short_absence_exempt: bool | None = None
    prior_worked_days: int | None = None
    hospital_stays: tuple[tuple[date, date], ...] | None = None
    has_dependants: bool | None = None
    dependants: int | None = None
    convalescence: tuple[tuple[date, date], ...] | None = None
    serious_illness: bool | None = None
    service_cause: bool | None = None
    serious_illness_kind: SeriousIllnessKind | None = None
    intensive_support_disability_illness: bool | None = None
    excluded_comporto_days: tuple[date, ...] | None = None
    periodic_check: bool | None = None
    daily_contributions: int | None = None
    inps_base: InpsSicknessBase | SpettacoloSicknessBase | None = None
    agricultural_days: AgriculturalDays | None = None
    inps_recognized: bool | None = None
    contractual_daily_wage_by_year: dict[int, Decimal] | None = None
    certified_until: date | None = None
    same_episode_certified_on: date | None = None
    unjustified_absence_hours_before: Decimal | None = None
    thermal_cure: bool = False
    missed_check_on: date | None = None
    checked_until: date | None = None
    wage_guarantee_net: Decimal | None = None
    during_notice: bool | None = None
    in_wage_guarantee: bool | None = None
    medical_visit_hours: Decimal | None = None
    continuous_work_days_before: int | None = None
    prior_normal_net_monthly_pay: Decimal | None = None
    waiting_monthly_global_addition: Decimal | None = None
    prior_inps_days_in_year: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        validate_episode(self)

    def long_stay_days(self, more_than: int, day: date) -> int:
        """Return the days up to ``day`` of the stays longer than ``more_than``.

        Returns:
            The days from the start of each such stay to ``day``, the stay
            of ``day`` included; zero when ``day`` is in no such stay.
        """
        stays = [
            (first, last)
            for first, last in self.hospital_stays or ()
            if (last - first).days + 1 > more_than
        ]
        if not any(first <= day <= last for first, last in stays):
            return 0
        return sum(
            (min(last, day) - first).days + 1 for first, last in stays if first <= day
        )

    @property
    def event_date(self) -> date:
        """First day of the episode: the date of the event."""
        return self.started_on

    @property
    def days(self) -> int:
        """Calendar days from :attr:`started_on` to :attr:`ended_on`."""
        return (self.ended_on - self.started_on).days + 1

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the days of the episode from ``first`` to ``last``.

        Returns:
            The first and last sick day of the interval, ``None`` when the
            episode does not touch it.
        """
        start, end = max(first, self.started_on), min(last, self.ended_on)
        return None if end < start else (start, end)

    def through(self, day: date) -> SicknessEpisode:
        """Return the episode cut at ``day``, the last day processed.

        Returns:
            The episode ending on ``day`` when it lasts beyond it, retaining
            the latest certificate end known before the cut.
        """
        known = max(self.ended_on, self.certified_until or self.ended_on)
        if self.ended_on <= day:
            return replace(self, certified_until=known)
        excluded = self.excluded_comporto_days
        if excluded is not None:
            excluded = tuple(d for d in excluded if d <= day)
        missed = self.missed_check_on
        known_missed = missed is not None and missed <= day
        return replace(
            self,
            ended_on=day,
            certified_until=known,
            hospital_stays=_cut(self.hospital_stays, day),
            convalescence=_cut(self.convalescence, day),
            excluded_comporto_days=excluded,
            missed_check_on=missed if known_missed else None,
            checked_until=self.checked_until if known_missed else None,
        )

    def before(self, day: date) -> SicknessEpisode | None:
        """Return the part of the episode before ``day``.

        Returns:
            The episode cut on the day before ``day``, ``None`` when it
            starts on or after ``day``.
        """
        if self.started_on >= day:
            return None
        return self.through(day - timedelta(days=1))


def _cut(
    spans: tuple[tuple[date, date], ...] | None, day: date
) -> tuple[tuple[date, date], ...] | None:
    """Return the parts of ``spans`` up to ``day``.

    Returns:
        Each span that starts by ``day``, ending at most on it; ``None``
        for ``None``.
    """
    if spans is None:
        return None
    return tuple((first, min(last, day)) for first, last in spans if first <= day)
