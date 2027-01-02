"""The clause that pays past the last day of an employment ended in probation."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["ProbationExitPay"]


class ProbationExitPay(BaseModel):
    """Pay to the half or to the end of the month of an exit in probation.

    Autoscuole art. 5 c. 5: "la retribuzione fino alla metà o alla fine del
    mese in corso, a seconda che la risoluzione avvenga entro la prima o la
    seconda quindicina del mese stesso", whichever party ends it.  Logistica
    art. 5 cc. 5-6 owes it "all'impiegato" alone, for a dismissal past the
    first month, the second for the quadri and level 1.  Servizi ambientali
    art. 5 c. 11: "la retribuzione globale per metà o per intero", a share of
    the month and not the days to its half.

    Attributes:
        longest_months: Months of the longest probation of the CCNL: an exit
            within them, without a stated probation, may owe the pay.
        longest_days_by_level: A shorter maximum in calendar days by level.
        longest_days_by_category: A shorter maximum taking precedence over level.
        longest_months_roles_by_level: Roles using the general month limit
            instead of their level's shorter limit.
        maximum_provenance: Source of role-specific maximum periods, if separate.
        dismissal_only: Whether only a dismissal owes it.
        whole_month: Whether an exit in either half pays through month end.
        month_shares: Whether the clause pays the half or the whole of the
            monthly pay itself, whatever the days since the hire, and not the
            days to the half or to the end of the month.
        employed_days_only: Codes of the allowances outside the pay the clause
            names: they are due for the days employed alone.
        categories: The worker categories it is for; empty for every one.
        roles: Roles (``Employment.roles``) it is for beside the categories
            (Chimica art. 2: "Gruppi 1), 2) e 3)", the last the qualifiche
            speciali); none when empty.
        apprentices: Whether it is for the apprentices too (Pulizia artigianato
            art. 58 point 4: "saranno retribuite le ore di lavoro
            effettivamente prestate").
        first_months: Months from the hire whose exits pay the days employed.
        first_months_by_level: Those months of a level with its own term.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    longest_months: int = Field(ge=1)
    longest_days_by_level: dict[str, int] = Field(default_factory=dict)
    longest_days_by_category: dict[WorkerCategory, int] = Field(default_factory=dict)
    longest_months_roles_by_level: dict[str, tuple[str, ...]] = Field(
        default_factory=dict
    )
    maximum_provenance: RuleProvenance | None = None
    dismissal_only: bool = False
    whole_month: bool = False
    month_shares: bool = False
    employed_days_only: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    roles: tuple[str, ...] = ()
    apprentices: bool = True
    first_months: int = Field(default=0, ge=0)
    first_months_by_level: dict[str, int] = Field(default_factory=dict)
    provenance: RuleProvenance
