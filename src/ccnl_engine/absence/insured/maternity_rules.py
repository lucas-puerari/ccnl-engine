"""CCNL maternity integration periods."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.absence.insured.inputs import MaternityVariableKind
from ccnl_engine.absence.insured.maternity_holiday import MaternityHoliday
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.sickness.window.rules import months_after

type Share = Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]


class MaternityRules(BaseModel):
    """What a CCNL adds to the INPS maternity indemnity.

    Attributes:
        integration_rate: Share of the pay the employer tops the indemnity
            up to; ``None`` for a CCNL that tops up the holidays only.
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
        integration_categories: Categories the top-up is for, every one when
            empty (Multiservizi art. 52: "Per le lavoratrici con mansioni
            impiegatizie").
        next_integration_rate: Target share after the first integration period.
        next_integration_days: Length of that following period in calendar days.
        parental_sixth_month: Whether the following period also covers parental
            leave immediately after the compulsory maternity leave.
        net_basis: Whether the measure is of the net pay (the INPS share,
            free of contributions, is grossed up by the worker's INPS rate).
        normal_pay_indemnity: Whether only the part of the INPS share for the
            normal pay is set against the top-up (Logistica art. 63 A c. 14,
            recalled by art. 64;
            :mod:`~ccnl_engine.sickness.base.normal.rules`).
        holiday: The target of a national holiday in the compulsory leave
            (Studi art. 110 c. 8: "in modo da raggiungere complessivamente il
            100%"), net of the INPS share and of the top-up of the day.
        paternity_holiday: The same target in a compulsory paternity leave.
        parental_holiday: The holiday target during optional (parental) leave.
        extra_month_share: Share of the 13th and the other extra months the
            employer pays for the months of the compulsory leave, when the
            CCNL limits it (ANASTE art. 45 c. 23: "la 13° mensilità
            limitatamente all'aliquota corrispondente al 20%"); ``None`` for
            the whole rateo.
        included_variable_kinds: Kinds of normally earned variable pay
            included in the employer's integration target; empty by default.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    integration_rate: Share | None = None
    integration_days: int | None = Field(default=None, ge=1)
    integration_months: int | None = Field(default=None, ge=1)
    integration_whole_leave: bool = False
    integration_categories: tuple[WorkerCategory, ...] = ()
    next_integration_rate: Share | None = None
    next_integration_days: int | None = Field(default=None, ge=1)
    parental_sixth_month: bool = False
    net_basis: bool = False
    normal_pay_indemnity: bool = False
    holiday: MaternityHoliday | None = None
    paternity_holiday: MaternityHoliday | None = None
    parental_holiday: MaternityHoliday | None = None
    extra_month_share: Share | None = None
    included_variable_kinds: frozenset[MaternityVariableKind] = frozenset()
    provenance: RuleProvenance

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
            after = months_after(started_on, self.integration_months)
            shorter = after.day < started_on.day  # a month without that day: whole
            return after if shorter else after - timedelta(days=1)
        if self.integration_days is None:
            return None
        return started_on + timedelta(days=self.integration_days - 1)

    def without_top_up(self) -> MaternityRules:
        """Return the rules of a worker the top-up of the leave is not for.

        Returns:
            The same rules with no share, length or category; the holidays stay.
        """
        return self.model_copy(
            update={
                "integration_rate": None,
                "integration_days": None,
                "integration_months": None,
                "integration_whole_leave": False,
                "integration_categories": (),
                "next_integration_rate": None,
                "next_integration_days": None,
            }
        )

    @model_validator(mode="after")
    def _check_next_period(self) -> Self:
        lengths = (self.integration_days, self.integration_months)
        stated = sum(length is not None for length in lengths)
        if stated + self.integration_whole_leave > 1:
            msg = "the maternity top-up lasts days, months or the whole leave"
            raise ValueError(msg)
        if (self.next_integration_rate is None) != (self.next_integration_days is None):
            msg = "the following maternity period requires a rate and days"
            raise ValueError(msg)
        if self.next_integration_rate is not None and (
            self.integration_rate is None or not stated
        ):
            msg = "the following maternity period requires a first period"
            raise ValueError(msg)
        if self.parental_sixth_month and self.next_integration_rate is None:
            msg = "parental sixth month requires a following maternity period"
            raise ValueError(msg)
        no_length = not stated and not self.integration_whole_leave
        if self.integration_categories and (no_length or self.parental_sixth_month):
            msg = "a top-up by category requires a length, and no parental month"
            raise ValueError(msg)
        others = (self.paternity_holiday, self.parental_holiday)
        if any(h is not None and h.categories for h in others):
            msg = "only the holiday of the compulsory leave goes by category"
            raise ValueError(msg)
        return self
