"""The clause that keeps the hours the leave matured at."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["PeriodHours"]


class PeriodHours(BaseModel):
    """The leave is paid at the hours of the months it matured in.

    Logistica art. 56 c. 22: when a worker passes from part time to full time
    or back, "nel relativo anno solare i ratei di retribuzione globale mensili
    relativi a tutti gli istituti contrattuali e legali sono calcolati in
    misura proporzionale all'effettiva durata della prestazione lavorativa nei
    due distinti periodi".

    Attributes:
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance: RuleProvenance | None = None
