"""Dated agreement rule for a pre-existing extra month's credit."""

from datetime import date

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class FourteenthPriorExtraOffset(BaseModel):
    """Offset extra remuneration months already paid at contract entry.

    Attributes:
        entry_on: Entry of the contract; a worker hired later had no such pay.
        notice_only: Whether an unstated amount is a notice, the fourteenth
            paid whole, and not a missing fact that stops the run: a clause
            repeated from old renewals that few workers still meet
            (Commercio art. 225 c. 4).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    entry_on: date
    notice_only: bool = False
    provenance: RuleProvenance
