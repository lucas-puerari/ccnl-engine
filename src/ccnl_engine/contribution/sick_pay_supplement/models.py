"""Additional sickness contribution of the employers of an INPS regime."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.types import NonNegativeRate

__all__ = ["SickPaySupplement"]


class SickPaySupplement(BaseModel):
    """Additional sickness contribution of the employers of an INPS regime.

    The employers whose staff INPS indemnifies at the rates of a regime
    (:class:`~ccnl_engine.sickness.indemnity.models.SickPayRegime`) pay it
    on top of the sector rate, e.g. the 0.77% of the pubblici esercizi
    (INPS circ. 71/1985, authorisation code 9P).  It is not IVS: the
    massimale does not cap it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employer_rate: NonNegativeRate
    provenance: RuleProvenance | None = None
