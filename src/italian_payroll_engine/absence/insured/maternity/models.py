"""CCNL maternity integration periods."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.inputs import MaternityVariableKind
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.window.rules import months_after

type Share = Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]


def _last_day(first: date, months: int) -> date:
    """Return the last of ``months`` calendar months from ``first``.

    Returns:
        The day before the same day of the month, or the last day of a shorter
        month.
    """
    after = months_after(first, months)
    return after if after.day < first.day else after - timedelta(days=1)


class MaternityRateChange(BaseModel):
    """New employer top-up target from the first covered day, not the event day."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    rate: Share
    provenance: RuleProvenance


class MaternityRules(BaseModel):
    """What a CCNL adds to the INPS maternity indemnity.

    Attributes:
        integration_rate: Share of the pay the employer tops the indemnity
            up to; ``None`` for a CCNL that tops up the holidays only.
        integration_rate_changes: Subsequent targets applied to the days of
            leave actually taken from their start date, including a leave
            begun before the change.
        integration_days: Days of the leave, from its first day, the
            top-up is due for (five months: 150).
        integration_months: The same length in calendar months, in place of
            the days (Turismo art. 179 c. 1: "per un periodo di cinque
            mesi", the 151 to 153 days from the first of the leave).
        integration_whole_leave: Whether the top-up is due for the whole
            leave, with no length of its own (Edilizia art. 81: "per il
            periodo di congedo di maternità").  The leave is longer than five
            months when the birth is late or early (D.Lgs. 151/2001 art. 16
            c. 1 b and d).
        integration_categories: Categories the top-up of the leave is for, every
            one when empty (Multiservizi art. 52: "Per le lavoratrici con
            mansioni impiegatizie").
        next_integration_rate: Target share after the first integration period.
        next_integration_days: Length of that following period in calendar days.
        next_integration_months: The same length in calendar months, in place
            of the days (Logistica art. 64 c. 1 b: "il 50% di essa per il 6°
            mese", the 28 to 31 days after the first five).
        parental_sixth_month: Whether the following period also covers parental
            leave immediately after the compulsory maternity leave.
        longest_absence_after_birth: Calendar months of absence after the birth,
            the optional leave included, past which the top-up is not due
            (Tessile-moda artigianato art. 65, ceramica: "sempre che l'assenza
            complessiva per maternità successiva alla data del parto non superi i
            7 mesi"); ``None`` without a limit.
        net_basis: Whether the measure is of the net pay (the INPS share,
            free of contributions, is grossed up by the worker's INPS rate).
        normal_pay_indemnity: Whether only the part of the INPS share for the
            normal pay is set against the top-up (Logistica art. 63 A c. 14,
            recalled by art. 64;
            :mod:`~italian_payroll_engine.sickness.base.normal.rules`).
        extra_months_withheld: Whether the part of the INPS share for the
            ratei of the extra months is left out of what is set against the
            top-up and withheld when they are paid (Tessile art. 95, nota a
            verbale n. 1: the top-up "non è comprensivo delle quote afferenti
            la tredicesima mensilità [...] che sono invece a carico
            dell'INPS").  On the days without a top-up nothing is withheld.
        holiday: The target of a national holiday in the compulsory leave
            (Studi art. 110 c. 8: "in modo da raggiungere complessivamente il
            100%"), net of the INPS share and of the top-up of the day.
        paternity_holiday: The same target in a compulsory paternity leave.
        parental_holiday: The holiday target during optional (parental) leave.
        extra_month_share: Share of the 13th and the other extra months the
            employer pays for the months of the compulsory leave, when the
            CCNL limits it (ANASTE art. 46 c. 23: "la 13° mensilità
            limitatamente all'aliquota corrispondente al 20%"); ``None`` for
            the whole rateo.
        unaccrued_extra_months: The extra months the leave accrues nothing of,
            whatever ``extra_month_share`` (Farmacie art. 63, the 14th:
            "Nessun obbligo incombe al datore di lavoro").
        included_variable_kinds: Kinds of normally earned variable pay
            included in the employer's integration target; empty by default.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    integration_rate: Share | None = None
    integration_rate_changes: tuple[MaternityRateChange, ...] = ()
    integration_days: int | None = Field(default=None, ge=1)
    integration_months: int | None = Field(default=None, ge=1)
    integration_whole_leave: bool = False
    integration_categories: tuple[WorkerCategory, ...] = ()
    next_integration_rate: Share | None = None
    next_integration_days: int | None = Field(default=None, ge=1)
    next_integration_months: int | None = Field(default=None, ge=1)
    parental_sixth_month: bool = False
    longest_absence_after_birth: int | None = Field(default=None, ge=1)
    net_basis: bool = False
    normal_pay_indemnity: bool = False
    extra_months_withheld: bool = False
    holiday: MaternityHoliday | None = None
    paternity_holiday: MaternityHoliday | None = None
    parental_holiday: MaternityHoliday | None = None
    extra_month_share: Share | None = None
    unaccrued_extra_months: frozenset[ExtraMonthKind] = frozenset()
    included_variable_kinds: frozenset[MaternityVariableKind] = frozenset()
    provenance: RuleProvenance

    def rate_on(self, day: date) -> Share | None:
        """Return the dated top-up target on a day of leave.

        Returns:
            The rate applicable to the day, or no top-up rate.
        """
        return next(
            (
                change.rate
                for change in reversed(self.integration_rate_changes)
                if change.valid_from <= day
            ),
            self.integration_rate,
        )

    def integration_end(self, started_on: date) -> date | None:
        """Return the last day the top-up of a leave is due for.

        Returns:
            The day before the one ``integration_months`` later, or the last
            of ``integration_days``; ``date.max``, after any leave, for
            ``integration_whole_leave``; ``None`` without a top-up of the leave.
        """
        if self.integration_whole_leave:
            return date.max
        if self.integration_months is not None:
            return _last_day(started_on, self.integration_months)
        if self.integration_days is None:
            return None
        return started_on + timedelta(days=self.integration_days - 1)

    def next_integration_end(self, first_ended_on: date) -> date:
        """Return the last day of the period after the first one.

        Args:
            first_ended_on: Last day of the first period, or of the compulsory
                leave a parental leave follows.

        Returns:
            The last of ``next_integration_months`` or ``next_integration_days``
            after it; ``first_ended_on`` without a following period.
        """
        if self.next_integration_months is not None:
            first = first_ended_on + timedelta(days=1)
            return _last_day(first, self.next_integration_months)
        return first_ended_on + timedelta(days=self.next_integration_days or 0)

    @model_validator(mode="after")
    def _check_next_period(self) -> Self:
        lengths = (self.integration_days, self.integration_months)
        stated = sum(length is not None for length in lengths)
        if stated + self.integration_whole_leave > 1:
            msg = "the maternity top-up lasts days, months or the whole leave"
            raise ValueError(msg)
        if self.integration_categories and self.integration_rate is None:
            msg = "the categories of a maternity top-up require its rate"
            raise ValueError(msg)
        following = (self.next_integration_days, self.next_integration_months)
        lasts = sum(length is not None for length in following)
        if lasts != (self.next_integration_rate is not None):
            msg = "the following maternity period requires a rate and days or months"
            raise ValueError(msg)
        if self.extra_months_withheld and (
            self.normal_pay_indemnity or self.parental_sixth_month
        ):
            msg = "the ratei withheld are those of a leave that counts them alone"
            raise ValueError(msg)
        if self.next_integration_rate is not None and (
            self.integration_rate is None or not stated
        ):
            msg = "the following maternity period requires a first period"
            raise ValueError(msg)
        if self.parental_sixth_month and self.next_integration_rate is None:
            msg = "parental sixth month requires a following maternity period"
            raise ValueError(msg)
        others = (self.paternity_holiday, self.parental_holiday)
        if any(h is not None and h.categories for h in others):
            msg = "only the holiday of the compulsory leave goes by category"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_longest_absence(self) -> Self:
        if self.longest_absence_after_birth and self.integration_rate is None:
            msg = "the longest absence of a maternity top-up requires its rate"
            raise ValueError(msg)
        return self
