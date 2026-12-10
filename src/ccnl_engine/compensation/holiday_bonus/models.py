"""A yearly bonus worth a share of named monthly elements (gratifica feriale)."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HolidayBonus"]


class HolidayBonus(BaseModel):
    """A bonus paid once a year as a share of the minimo and named allowances.

    Ceramica art. 44: "Nel corso del mese di luglio sarà corrisposta ai
    lavoratori una gratifica feriale nella misura del 12% del totale di
    minimo contrattuale e IPO", in twelfths of the months of service of
    the year from 1 July to 30 June, a fraction of a month over 15 days
    counting whole.  The regular run of :attr:`payment_month` pays it for
    the twelve months before that month; the run that closes an employment
    pays the twelfths of the months since the last of those windows.

    Attributes:
        rate: Share of the monthly elements a full year of service pays.
        base_allowances: Codes of the fixed allowances of the level that
            enter the base besides the minimo (``IPO``); the seniority and
            every other element stay out.
        payment_month: Month whose regular run pays the bonus; the window
            is the twelve months that end with the month before it, so the
            bonus is paid in February to December.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Decimal = Field(gt=0, le=1)
    base_allowances: tuple[str, ...] = ()
    payment_month: int = Field(ge=2, le=12)
    provenance: RuleProvenance
