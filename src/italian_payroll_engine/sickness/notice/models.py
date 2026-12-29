"""The clause that pays an illness that starts while the notice is worked."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["NoticeSickness"]


class NoticeSickness(BaseModel):
    """The pay of an illness that starts while the notice is worked.

    Unimatica-Confapi, article on the injury at work (text signed on 9 July
    2018, p. 77): "Se il lavoratore cade ammalato mentre presta la propria
    opera durante il periodo di preavviso, il datore di lavoro [...]
    corrisponderà la normale retribuzione per le ore lavorative mancanti al
    compimento del periodo di preavviso, con la detrazione di quanto è dovuto,
    per i giorni stessi, dall'INPS".

    Attributes:
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    provenance: RuleProvenance
