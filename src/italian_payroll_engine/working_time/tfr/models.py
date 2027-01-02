"""The CCNL rule on overtime and premiums in the TFR base."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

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
        ordinary_hours: The ordinary pay of an hour added within the normal
            week, apart from its premium, and of a holiday hour left without
            rest (Sanità privata arts. 22 and 31: the hour of art. 58, whose
            elements art. 73 names one by one); ``None`` follows ``premiums``.
        second_level_bonus: The productivity bonus of a second-level
            agreement that does not say (Logistica art. 37 c. 2: in "salvo che
            l'esclusione dal T.F.R. sia prevista dagli accordi di secondo
            livello"), out under ``EXCLUDED`` (Sanità privata art. 73: a closed
            list without it); ``None`` keeps the policy of the pay item.
        piecework: The piecework profit, that of the days away included
            (Chimica affini PMI art. 63: a closed list without it); ``None``
            keeps the policy of the pay item, in the base.
        individual: The elements agreed with the worker
            (``Employment.individual_elements``), out of the base when
            ``EXCLUDED`` (the same, annex 12 of 2006: the list of the tanneries has
            no increase of merit); ``None`` leaves what each element says.
        provenance: Source of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    overtime: SupplementTfr
    premiums: SupplementTfr
    ordinary_hours: SupplementTfr | None = None
    second_level_bonus: SupplementTfr | None = None
    piecework: SupplementTfr | None = None
    individual: SupplementTfr | None = None
    provenance: RuleProvenance
