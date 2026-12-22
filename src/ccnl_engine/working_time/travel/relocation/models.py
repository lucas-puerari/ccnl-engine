"""The diaria of a transfer owed for a number of days, by the family."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["RelocationDays"]


class RelocationDays(BaseModel):
    """Days of diaria a transfer pays to the workers of some levels.

    Commercio, Protocollo operatori di vendita art. 10: "È dovuta inoltre la
    diaria per giorni 10 all'Operatore di Vendita celibe o senza congiunti
    conviventi a carico e per giorni 20 oltre un giorno per ogni figlio a
    carico all'Operatore di Vendita con famiglia".  The worker's own diaria
    is paid for these days, none for each member of the family.  The days
    are the whole of the transfer: state it in one event, since each event
    of a transfer is paid them.

    Attributes:
        levels: Level codes the clause applies to.
        alone: Days of a worker without dependants living with them.
        family: Days of a worker with a family.
        per_child: Days added for each dependent child.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    alone: int = Field(ge=1)
    family: int = Field(ge=1)
    per_child: int = Field(default=0, ge=0)
