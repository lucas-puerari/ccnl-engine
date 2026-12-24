"""The CCNL rule on overtime and premiums in the TFR base."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from ccnl_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["SupplementTfr", "SupplementTfrRule"]


class SupplementTfr(StrEnum):
    """Whether a pay for time worked enters the TFR base.

    Attributes:
        INCLUDED: The CCNL puts it in.
        EXCLUDED: The CCNL keeps it out (art. 2120 c. 2 c.c.: "Salvo diversa
            previsione dei contratti collettivi").
        IF_REGULAR: The CCNL says nothing of its own, so the law decides:
            in when paid "a titolo non occasionale" (art. 2120 c. 2 c.c.).
    """

    INCLUDED = "included"
    EXCLUDED = "excluded"
    IF_REGULAR = "if_regular"


class SupplementTfrRule(BaseModel):
    """What the CCNL says of overtime and premiums in the TFR base.

    A band with its own value (``SupplementBand.tfr``, ``OvertimeBand.tfr``)
    prevails.  A CCNL without the rule has not been read: its supplements
    stay out of the base, with a notice.

    Attributes:
        overtime: Work beyond the normal hours, its premium included.
        premiums: The premiums on normal hours (night, shift, Sunday and
            holiday work) with the hours paid apart with them, and the
            part-time and multi-week hours within the normal week.
        second_level_bonus: The productivity bonus of a second-level
            agreement that does not say (Logistica art. 37 c. 2: in "salvo che
            l'esclusione dal T.F.R. sia prevista dagli accordi di secondo
            livello"); ``None`` keeps the policy of the pay item.
        provenance: Source of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    overtime: SupplementTfr
    premiums: SupplementTfr
    second_level_bonus: SupplementTfr | None = None
    provenance: RuleProvenance
