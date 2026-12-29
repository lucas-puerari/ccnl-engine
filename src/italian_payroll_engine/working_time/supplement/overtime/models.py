"""The overtime hours a fixed amount of the shift is paid on too."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

__all__ = ["OvertimeHours"]


class OvertimeHours(BaseModel):
    """The overtime an added amount per hour is due on, besides its premium.

    Chimica art. 9 H: the amount "per il lavoro effettuato in turno notturno"
    is due "per le prestazioni effettivamente svolte", an added shift too, whose
    percentage alone absorbs that of the shift (letter D).

    Attributes:
        kinds: Kinds of overtime worked on the shift.
        roles: Role codes of the workers on such shifts; the overtime of
            another worker is no work of a shift.
        provenance: Source of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kinds: tuple[OvertimeKind, ...] = Field(min_length=1)
    roles: tuple[str, ...] = Field(min_length=1)
    provenance: RuleProvenance
