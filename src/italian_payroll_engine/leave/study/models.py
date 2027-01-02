"""The hours of paid study permits a CCNL grants.

Commercio art. 169 c. 2 (2026 text, PDF p. 191): to the students who sit
exams "altri 5 giorni retribuiti, pari a 40 ore lavorative all'anno, per la
relativa preparazione"; art. 174 (PDF p. 195): "permessi retribuiti per un
massimo di 150 ore pro capite in un triennio".  Art. 95 (PDF p. 96) sizes
both for a part-time worker by art. 88: the reduced over the full hours.
"""

from __future__ import annotations

from decimal import Decimal  # noqa: TC003
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.leave.term.models import TermLeaveBank  # noqa: TC001
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["StudyPermitAllowance", "StudyPermitKind", "StudyPermits"]


class StudyPermitKind(StrEnum):
    """What a paid study permit is for.

    Attributes:
        EXAM_PREPARATION: To prepare an exam, on top of the days of the
            exams themselves (art. 10 L. 300/1970).
        RIGHT_TO_STUDY: To attend a course of study.
        EXAM_SELECTION: A day of examination, selection or eligible elective training.
        COMPULSORY_SCHOOLING: To attend the courses that make up for the
            compulsory schooling, where the CCNL grants more hours for them
            (Terme art. 48 VI: "sono elevate fino ad un massimo di 150 ore").
    """

    EXAM_PREPARATION = "exam_preparation"
    RIGHT_TO_STUDY = "right_to_study"
    COMPULSORY_SCHOOLING = "compulsory_schooling"
    UNIVERSITY_EXAM = "university_exam"
    GRADUATION_EXAM = "graduation_exam"
    EXAM_SELECTION = "exam_selection"


class StudyPermitAllowance(BaseModel):
    """The units of one kind of study permit a full-time worker is granted.

    Attributes:
        hours: Hours of the whole period.
        years: Years the hours are granted for.
        part_time_proportional: Whether a part-time worker's hours are in
            the proportion of the reduced to the full weekly hours.
        vertical_whole: Whether a vertical or mixed part-timer keeps the hours
            whole, the clause granting days of work and not reducing their number
            (Telecomunicazioni art. 34 c. 3: "i due giorni lavorativi, precedenti
            la sessione di esami", each of the hours of the full-time day).
        annual_days: Whole paid days per calendar year, instead of an hourly bank.
        four_day_week_divisor: Reference week for the compressed four-day bank.
        fixed_term_bank: Separate eligibility and proration for a fixed term.
        provenance: Source of the hours and of the proportion.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal | None = Field(default=None, gt=0)
    years: int = Field(ge=1)
    part_time_proportional: bool
    vertical_whole: bool = False
    per_event_hours: Decimal | None = Field(default=None, gt=0)
    required_role: str | None = None
    annual_days: int | None = Field(default=None, ge=1)
    four_day_week_divisor: int | None = Field(default=None, ge=5, le=6)
    fixed_term_bank: TermLeaveBank | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _limit(self) -> StudyPermitAllowance:
        limits = (self.hours, self.per_event_hours, self.annual_days)
        if sum(limit is not None for limit in limits) != 1:
            msg = "a study allowance needs exactly one hours limit or annual day limit"
            raise ValueError(msg)
        return self

    def hours_for(
        self, part_time_ratio: Decimal | None, *, vertical: bool = False
    ) -> Decimal:
        """Return the hours of a worker of ``part_time_ratio``.

        Args:
            part_time_ratio: The reduced over the full hours, ``None`` full time.
            vertical: Whether the part time is vertical or mixed.

        Returns:
            The hours, in proportion for a part-time worker when the CCNL
            says so.
        """
        limit = self.hours if self.hours is not None else self.per_event_hours
        assert limit is not None
        if part_time_ratio is None or not self.part_time_proportional:
            return limit
        if vertical and self.vertical_whole:
            return limit
        return limit * part_time_ratio


class StudyPermits(BaseModel):
    """The study permits of a CCNL, by :class:`StudyPermitKind`."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    exam_preparation: StudyPermitAllowance | None = None
    right_to_study: StudyPermitAllowance | None = None
    compulsory_schooling: StudyPermitAllowance | None = None
    university_exam: StudyPermitAllowance | None = None
    graduation_exam: StudyPermitAllowance | None = None
    exam_selection: StudyPermitAllowance | None = None

    def of(self, kind: StudyPermitKind) -> StudyPermitAllowance | None:
        """Return the allowance of ``kind``.

        Returns:
            The allowance, ``None`` when the CCNL grants none.
        """
        allowances = {
            StudyPermitKind.EXAM_PREPARATION: self.exam_preparation,
            StudyPermitKind.RIGHT_TO_STUDY: self.right_to_study,
            StudyPermitKind.COMPULSORY_SCHOOLING: self.compulsory_schooling,
            StudyPermitKind.UNIVERSITY_EXAM: self.university_exam,
            StudyPermitKind.GRADUATION_EXAM: self.graduation_exam,
            StudyPermitKind.EXAM_SELECTION: self.exam_selection,
        }
        return allowances[kind]
