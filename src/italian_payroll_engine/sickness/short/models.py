"""Deductions on short sickness events, by their rank in the year.

Igiene ambientale art. 43 G c. 1: when the yearly absence rate of the
company reaches 4.7%, in the next calendar year "per ogni episodio di
malattia [...] di durata pari o inferiore a 5 giorni di assenza" the
company deducts 35 EUR "a partire dal 6º evento morboso (ovvero dal 5º se
le assenze complessivamente considerate hanno comunque già superato i 13
giorni [...])", 45 EUR "dal 9º evento morboso in poi", and "a partire dal
12º evento morboso [...] le giornate di assenza verranno computate in via
definitiva in misura doppia ai fini del raggiungimento dei limiti del
periodo di comporto", "fatto comunque salvo quanto indennizzato dall'INPS".
C. 3 leaves out the serious illnesses, the pregnancy and the hospital.

Appendix B, art. 46 lett. C c. 2 of the CCNL of 6 December 2016: "al
superamento di 13 giorni calendariali di assenza, anche non continuativi,
oppure dopo 6 eventi morbosi [...], in caso di ulteriori eventi morbosi di
durata da uno a sei giorni", 45 EUR "per ognuno dei primi 4 eventi" and 40
EUR for each later one.
"""

from __future__ import annotations

import itertools
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ShortDeductionBand", "ShortSicknessAllowance", "ShortSicknessDeductions"]


class ShortDeductionBand(BaseModel):
    """The deduction of the short events from one rank of the year.

    Attributes:
        from_event: Rank of the first short event of the year it holds for.
        amount: EUR deducted for each such event, full time.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    from_event: int = Field(ge=1)
    amount: Decimal = Field(gt=0)


class ShortSicknessAllowance(BaseModel):
    """The sickness of a year that passes before any deduction.

    Attributes:
        events: Events of the year, of any length, after which each further
            short one is deducted.
        days: Days of absence of the year past which it is too.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    events: int = Field(ge=0)
    days: int = Field(ge=0)


class ShortSicknessDeductions(BaseModel):
    """Deductions and double counting of the short events of a year.

    The events are the episodes of at most ``max_days`` calendar days that
    start in the calendar year, a relapse continuing its event; the earlier
    ones are those of the recorded history.  An event the CCNL exempts is
    neither deducted nor counted: a stated ``short_absence_exempt``, a hospital
    stay or a serious illness.

    Attributes:
        max_days: Calendar days of an episode that is a short event.
        bands: Deductions by rank, in increasing rank.
        allowance: The sickness of the year that is free; the rank of an event
            then counts the deducted ones alone.  ``None`` counts every short
            event.
        early_from_event: Rank from which the first band holds when the
            earlier short events already exceed ``early_after_days``.
        early_after_days: Sick days of the earlier short events of the year
            past which the first band holds from ``early_from_event``.
        double_from_event: Rank from which the days of a short event count
            twice towards the comporto; ``None`` for never.
        part_time_proportional: Whether a part-time worker owes the amounts
            in proportion to the hours.
        provenance: Source of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    max_days: int = Field(ge=1)
    bands: tuple[ShortDeductionBand, ...] = Field(min_length=1)
    allowance: ShortSicknessAllowance | None = None
    early_from_event: int | None = Field(default=None, ge=1)
    early_after_days: int | None = Field(default=None, ge=0)
    double_from_event: int | None = Field(default=None, ge=1)
    part_time_proportional: bool = True
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _increasing(self) -> Self:
        ranks = [b.from_event for b in self.bands]
        if any(b <= a for a, b in itertools.pairwise(ranks)):
            msg = f"short sickness bands must increase in rank; got {ranks}"
            raise ValueError(msg)
        if (self.early_from_event is None) != (self.early_after_days is None):
            msg = "early_from_event and early_after_days go together"
            raise ValueError(msg)
        return self

    def amount(self, rank: int, days_before: int) -> Decimal:
        """Return the deduction of the short event of ``rank``.

        Args:
            rank: Rank of the event among the short events of the year.
            days_before: Sick days of the earlier short events of the year.

        Returns:
            The amount of the highest band the rank reaches, the first band
            from ``early_from_event`` past ``early_after_days``; zero below.
        """
        early = (
            self.early_from_event is not None
            and self.early_after_days is not None
            and rank >= self.early_from_event
            and days_before > self.early_after_days
        )
        if early:
            rank = max(rank, self.bands[0].from_event)
        held = [b.amount for b in self.bands if b.from_event <= rank]
        return held[-1] if held else Decimal(0)
