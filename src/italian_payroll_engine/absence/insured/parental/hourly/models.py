"""The rule of a CCNL on the parental leave by the hour.

Art. 32 c. 1-bis D.Lgs. 151/2001 leaves to collective bargaining the ways
of the leave by the hour, the hourly base and "l'equiparazione di un
determinato monte ore alla singola giornata lavorativa"; c. 1-ter applies
its general criterion (half the average daily hours a day, two such days a
day of leave, no cumulation with the other permits and rests of the
decree) "in assenza di una contrattazione collettiva che disciplini
compiutamente il congedo parentale su base oraria" (INPS circ. 152/2015
par. 2.1 and 2.2).  A CCNL that sets no hours to a day of leave leaves the
criterion in force.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ParentalHourlyClause"]


class ParentalHourlyClause(BaseModel):
    """What a CCNL sets for the parental leave by the hour.

    Attributes:
        day_hours: Hours of a full-time worker that make one day of leave;
            ``None`` when the CCNL does not set them.
        day_hours_by_role: National day equivalents for specified roles.
        minimum_daily_hours: Minimum duration of a daily leave period.
        local_agreement_optional: Apply the national schedule without asking
            whether a local agreement exists.
        month_hours: Hours that make a month of leave, thirty days (Studi
            art. 114: "per ogni mese di congedo parentale [...] 174 ore di
            congedo"), in place of ``day_hours``; INPS pays each hour, so
            the hours need not make whole days.
        regulated: The CCNL regulates the ways of the leave by the hour
            (art. 32 c. 1-bis), so the general criterion of c. 1-ter, which
            applies "In caso di mancata regolamentazione [...] delle
            modalità di fruizione", does not: without ``day_hours`` a day
            of leave is the average daily hours (INPS circ. 152/2015 par.
            2.2), with no half-day rule and no ban on cumulation.
        part_time_scaled: The CCNL scales ``day_hours`` by the part-time
            ratio.
        daily_quota_hours: The hours of leave are deducted at the CCNL daily
            quota over the average daily hours, not at the hourly base
            (Autorimesse art. 79 b: "gli importi orari del trattamento
            economico si determinano dividendo la retribuzione giornaliera
            per la durata dell'orario giornaliero").
        effective_from: First day the CCNL rule applies, ``None`` for every
            day of the CCNL; before it the general criterion applies.
        provenance: The CCNL clause, or the law and the CCNL text searched
            when the CCNL is silent.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_hours: Decimal | None = Field(default=None, gt=0)
    month_hours: Decimal | None = Field(default=None, gt=0)
    day_hours_by_role: dict[str, Annotated[Decimal, Field(gt=0)]] = Field(
        default_factory=dict
    )
    minimum_daily_hours: Decimal | None = Field(default=None, gt=0)
    local_agreement_optional: bool = False
    part_time_scaled: bool = False
    regulated: bool = False
    daily_quota_hours: bool = False
    effective_from: date | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_measure(self) -> Self:
        if self.day_hours is not None and self.month_hours is not None:
            msg = "the hours of a day of leave or of a month of it, not both"
            raise ValueError(msg)
        return self

    def equivalent_day(self, roles: frozenset[str]) -> Decimal | None:
        """Return the role's national day equivalent, otherwise the standard one.

        Returns:
            The highest stated equivalent among matching roles, or ``day_hours``.
        """
        return max(
            (hours for role, hours in self.day_hours_by_role.items() if role in roles),
            default=self.day_hours,
        )

    def sets_hours_on(self, day: date) -> bool:
        """Return whether the CCNL's own hours to a day of leave apply on ``day``.

        Returns:
            ``True`` when the clause sets ``day_hours`` or ``month_hours`` and
            is in force on ``day``; ``False`` when the general criterion applies.
        """
        if self.day_hours is None and self.month_hours is None:
            return False
        return self.effective_from is None or day >= self.effective_from

    def criterion_on(self, day: date) -> bool:
        """Return whether the general criterion of art. 32 c. 1-ter applies.

        Returns:
            ``True`` on a day before the clause, or when the CCNL neither
            regulates the leave by the hour nor sets its hours.
        """
        before = self.effective_from is not None and day < self.effective_from
        unset = self.day_hours is None and self.month_hours is None
        return before or (unset and not self.regulated)
