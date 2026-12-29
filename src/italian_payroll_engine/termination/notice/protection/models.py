"""The notice clauses that protect a new parent or a worker on probation."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["ProbationNotice"]


class ProbationNotice(BaseModel):
    """The notice within the probation of some workers.

    Lavoro domestico art. 12 c. 4: a worker "assunto come prima provenienza da
    altra Regione, senza avere trasferito la propria residenza" dismissed in
    the probation without just cause has "un preavviso di 3 giorni o, in
    difetto, la retribuzione corrispondente".  FISM art. 27.5, for the
    apprentices: "è reciproco il diritto di risolvere il rapporto con un
    preavviso scritto di almeno tre giorni".

    Attributes:
        role: The role code (``Employment.roles``) that states those facts;
            ``None`` for the clause of the apprentices.
        both_parties: Whether a resignation owes it too.
        days: Calendar days of notice.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str | None = Field(default=None, min_length=1)
    both_parties: bool = False
    days: int = Field(ge=1)
