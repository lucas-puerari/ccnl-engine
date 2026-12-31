"""The piecework profit a CCNL guarantees."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["PieceworkGuarantee", "PieceworkRules"]


class PieceworkGuarantee(BaseModel):
    """A share of an average hourly profit the hours of a kind are paid at least.

    Attributes:
        share: Share of the average.
        with_minimum: Whether the minimum profit of the CCNL is due too, when
            higher.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=0, le=Decimal(1))
    with_minimum: bool = True


class PieceworkRules(BaseModel):
    """The minimum piecework profit (utile di cottimo) of a CCNL.

    Federmeccanica art. 2: the tariffs must give "un utile di cottimo non
    inferiore alle seguenti percentuali dei minimi di paga base", one by level;
    Gomma plastica art. 22 sets one for all (8%, and 0.52 euro a month that this
    rule does not hold).  The base is the hour of the paga base of the level.

    Attributes:
        minimum: Share of the hourly minimo owed at every level; ``None``
            when it goes by level.
        minimum_by_level: That share by level; a level outside it has none.
        minimum_by_role: The shares by level of the workers with a role
            (``Employment.roles``), in place of ``minimum_by_level`` (Confapi
            art. 37 point 2: the table of the goldsmiths' firms).
        base_deduction: Monthly amount by level taken off the minimo the shares are
            of (Chimica affini PMI art. 28: "detratta la contingenza di cui all'art.
            19 del CCNL 14.5.1994").
        base_allowances: Codes of allowances included in the monthly base.
        guarantees: Shares of an average profit, by the kind of the hours
            (``PieceworkEvent.guarantee``).
        apprentices: Whether an apprentice may be paid by piecework.
        premium_role: Role (``Employment.roles``) of the worker whose
            overtime, night, holiday and shift premiums are measured on the
            hour raised by the minimum profit (Federmeccanica p. 121: "i
            lavoratori normalmente lavoranti a cottimo" and the concottimisti);
            ``None`` when the CCNL has no such rule.
        element: Code of the individual element that states the profit, in a
            CCNL whose hourly percentages count it
            (:mod:`~italian_payroll_engine.variable_pay.piecework.element.rules`): a
            ``PieceworkEvent`` is then refused; ``None`` pays the event.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    minimum: TimeSeries | None = None
    minimum_by_level: Mapping[str, TimeSeries] = Field(default_factory=dict)
    minimum_by_role: Mapping[str, Mapping[str, TimeSeries]] = Field(
        default_factory=dict
    )
    base_deduction: Mapping[str, Decimal] = Field(default_factory=dict)
    base_allowances: frozenset[str] = frozenset()
    guarantees: Mapping[str, PieceworkGuarantee] = Field(default_factory=dict)
    apprentices: bool = True
    premium_role: str | None = None
    element: str | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_minimum(self) -> Self:
        if self.minimum is not None and self.minimum_by_level:
            msg = "the piecework minimum is one for all the levels or by level"
            raise ValueError(msg)
        if self.minimum is None and not (self.minimum_by_level or self.guarantees):
            msg = "piecework needs a minimum by level, a common minimum or a guarantee"
            raise ValueError(msg)
        return self

    def base_of(self, minimo: Decimal, level_code: str | None) -> Decimal:
        """Return the monthly base the minimum shares are of.

        Returns:
            ``minimo`` less the deduction of the level, never below zero.
        """
        return max(Decimal(0), minimo - self.base_deduction.get(level_code or "", 0))

    def minimum_of(
        self, level_code: str | None, roles: frozenset[str] | None
    ) -> TimeSeries | None:
        """Return the minimum share of a level, for who holds ``roles``.

        Returns:
            The one for all, else that of ``level_code``; ``None`` when the
            clause names no share for it.
        """
        if self.minimum is not None:
            return self.minimum
        if level_code is None:
            return None
        held = sorted(self.minimum_by_role.keys() & (roles or frozenset()))
        table = self.minimum_by_role[held[0]] if held else self.minimum_by_level
        return table.get(level_code)
