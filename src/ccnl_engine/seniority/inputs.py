"""Recognised seniority of the worker, a fact as of a date."""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from ccnl_engine.employment.fact.inputs import FEATURE
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.seniority.earned import EarnedIncrements
from ccnl_engine.validators import (
    parse_enum,
    require_date,
    require_instance,
    require_int,
    require_str,
)

__all__ = [
    "EarnedIncrements",
    "SeniorityFact",
    "SeniorityPromotion",
    "SenioritySource",
]

_REMEDIATION = "Compute only runs from the start of the recognised service."


class SenioritySource(StrEnum):
    """Where the caller read the recognised seniority from.

    Attributes:
        EMPLOYER_RECORDS: The personnel file or the libro unico del lavoro.
        PAYSLIP: A previous payslip of the same employment.
        EMPLOYMENT_CONTRACT: The letter of hire, for a seniority recognised
            on hiring (anzianita convenzionale).
    """

    EMPLOYER_RECORDS = "employer_records"
    PAYSLIP = "payslip"
    EMPLOYMENT_CONTRACT = "employment_contract"


@dataclass(frozen=True, slots=True)
class SeniorityPromotion:
    """The last change of level of the worker, for the increments it reprices.

    Some CCNLs reprice the increments matured before a promotion at the
    amounts of the new level only when the next increment matures
    (Turismo art. 158 c. 6: "gli importi relativi agli scatti precedenti
    saranno ricalcolati in base al nuovo valore al momento di maturazione
    del nuovo scatto"); until then they keep the amount of the level they
    were matured at.  A :class:`~ccnl_engine.CompetenceYearPlan` derives it
    from an :class:`~ccnl_engine.inputs.EmploymentChange` of level; state it
    for a promotion before the plan or for a single run.

    Attributes:
        effective_on: First day of the new level.
        from_level: Level code before the change.

    Raises:
        InvalidInputError: When ``effective_on`` is not a date or
            ``from_level`` is blank.
    """

    effective_on: date
    from_level: str

    def __post_init__(self) -> None:  # noqa: D105
        require_date(
            self.effective_on, "SeniorityPromotion.effective_on", feature=FEATURE
        )
        require_str(
            self.from_level,
            "SeniorityPromotion.from_level",
            feature=FEATURE,
            non_blank=True,
        )


@dataclass(frozen=True, slots=True)
class SeniorityFact:
    """Recognised seniority of the worker, for seniority increments.

    The seniority is a fact as of a date: the engine ages it to each run.
    The increments and the service-gated allowances of a run use the
    months of service completed by the first day of its competence month,
    so an increment matured during a month is paid from the next one, and
    service starting within the month counts zero months (see
    :meth:`months_in_month`).  A month is complete on the same day of the
    following month.

    Use :meth:`since` when the caller knows the date the recognised
    seniority starts from instead of a count of months.

    Attributes:
        months: Completed months of recognised service on ``as_of``,
            ``>= 0``.
        as_of: Date the months are counted at.
        source: Where the seniority was read from; a string value of
            :class:`SenioritySource` is accepted and normalized.
        earned: The increments matured on ``as_of`` whose amount stays as
            matured (:class:`EarnedIncrements`).  The runs pay that amount
            and add only the increments matured after ``as_of``, priced by
            the CCNL table of the run, up to its maximum count.  ``None``
            prices every increment by that table.
        promotion: The last change of level (:class:`SeniorityPromotion`),
            read only by a CCNL that reprices the earlier increments at the
            next increment; ``None`` when the level never changed or the
            change is older than the last increment.
        birth_date: Date of birth of the worker, read only by a CCNL that
            counts the increments from an age (Turismo Art. 158 c. 2: from
            the eighteenth birthday); ``None`` counts them from the start.
        career_months: Completed months on ``as_of`` of the career a CCNL
            counts apart from the service, aged like ``months``, read by
            the allowances gated on it (Farmacie Tabella C: the years in
            level 1 and Area Q); ``None`` reads the service months instead.
        apprenticeship_months: Completed months in a past apprenticeship
            followed by continued employment, separate from ``months``.
            Zero confirms no preceding apprenticeship; ``None`` leaves the
            duration unknown when a CCNL requires a fractional credit.

    Raises:
        InvalidInputError: When ``months`` is not a non-negative int,
            ``as_of`` is not a date, ``source`` names no source,
            ``earned`` is not :class:`EarnedIncrements`, ``promotion``
            is not :class:`SeniorityPromotion`, ``birth_date`` is not a
            date, ``career_months`` or ``apprenticeship_months`` is not a
            non-negative int.
    """

    months: int
    as_of: date
    source: SenioritySource
    earned: EarnedIncrements | None = None
    promotion: SeniorityPromotion | None = None
    birth_date: date | None = None
    career_months: int | None = None
    apprenticeship_months: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_int(self.months, "SeniorityFact.months", feature=FEATURE, minimum=0)
        require_date(self.as_of, "SeniorityFact.as_of", feature=FEATURE)
        source = parse_enum(
            self.source, SenioritySource, "SeniorityFact.source", feature=FEATURE
        )
        object.__setattr__(self, "source", source)
        require_instance(
            self.earned,
            EarnedIncrements,
            "SeniorityFact.earned",
            feature=FEATURE,
            optional=True,
        )
        require_date(
            self.birth_date, "SeniorityFact.birth_date", feature=FEATURE, optional=True
        )
        require_int(
            self.career_months,
            "SeniorityFact.career_months",
            feature=FEATURE,
            minimum=0,
            optional=True,
        )
        require_int(
            self.apprenticeship_months,
            "SeniorityFact.apprenticeship_months",
            feature=FEATURE,
            minimum=0,
            optional=True,
        )
        require_instance(
            self.promotion,
            SeniorityPromotion,
            "SeniorityFact.promotion",
            feature=FEATURE,
            optional=True,
        )

    @classmethod
    def since(cls, recognised_from: date, source: SenioritySource) -> SeniorityFact:
        """Return the seniority that starts on ``recognised_from``.

        Args:
            recognised_from: First day of recognised service, which may
                precede the hire date when the employer recognises earlier
                service.
            source: Where the date was read from.

        Returns:
            Zero months as of ``recognised_from``.
        """
        return cls(months=0, as_of=recognised_from, source=source)

    def months_at(self, day: date) -> int:
        """Return the completed months of recognised service on ``day``.

        Args:
            day: The date to age the seniority to; it may precede
                ``as_of``.

        Returns:
            ``months`` plus the whole months from ``as_of`` to ``day``,
            minus them when ``day`` precedes ``as_of``.

        Raises:
            InvalidInputError: When ``day`` precedes the start of the
                recognised service.
        """
        months = self._aged(day)
        if months < 0:
            raise InvalidInputError(
                self._before_service(day),
                field="Employment.seniority",
                feature=FEATURE,
                remediation=_REMEDIATION,
            )
        return months

    def service_months_on(self, day: date) -> int | None:
        """Return the completed months of recognised service on ``day``.

        Returns:
            The months of :meth:`months_at`; ``None`` when the recognised
            service starts after ``day``.
        """
        months = self._aged(day)
        return None if months < 0 else months

    def months_in_month(self, year: int, month: int) -> int:
        """Return the months of service a run of a month counts.

        A run counts the months completed by the first day of its month.
        Service that starts within the month counts zero months: the hire
        month of a worker whose seniority is recognised from the hire date.

        Args:
            year: Year of the competence month.
            month: Competence month, 1-12.

        Returns:
            The completed months on the first day of the month, at least 0.

        Raises:
            InvalidInputError: When the recognised service starts after the
                last day of the month.
        """
        last = date(year, month, calendar.monthrange(year, month)[1])
        if self._aged(last) < 0:
            raise InvalidInputError(
                self._before_service(last),
                field="Employment.seniority",
                feature=FEATURE,
                remediation=_REMEDIATION,
            )
        return max(0, self._aged(date(year, month, 1)))

    def career_months_in_month(self, year: int, month: int) -> int | None:
        """Return the career months a run of a month counts, if stated.

        Returns:
            ``career_months`` aged to the first day of the month, at least
            0; ``None`` when the career is not stated.
        """
        return self.career_months_at(date(year, month, 1))

    def career_months_at(self, day: date) -> int | None:
        """Return the completed career months on ``day``, if stated.

        Returns:
            ``career_months`` aged like ``months`` to ``day``, at least 0;
            ``None`` when the career is not stated.
        """
        if self.career_months is None:
            return None
        return max(0, self.career_months + self._aged(day) - self.months)

    def part_month_on(self, day: date) -> bool:
        """Return whether the service on ``day`` runs past its completed months.

        Returns:
            ``True`` unless ``day`` is the day a month of service completes
            (the day of the month of ``as_of``).
        """
        return day.day != self.as_of.day

    def _aged(self, day: date) -> int:
        elapsed = (day.year - self.as_of.year) * 12 + day.month - self.as_of.month
        if day.day < self.as_of.day:
            elapsed -= 1
        return self.months + elapsed

    def _before_service(self, day: date) -> str:
        return f"seniority of {self.months} months on {self.as_of} starts after {day}"
