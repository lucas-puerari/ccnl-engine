"""The employer share of the sick pay INPS recognition conditions."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["recognised_share"]


def recognised_share(rules: SickPayRules, episode: SicknessEpisode) -> SickPayRules:
    """Return the rules without an employer share INPS has not recognised.

    Pubblici esercizi art. 250 c. 3 (art. 266 c. 3 for the alberghi diurni):
    "L'integrazione prevista alla lettera b) non è dovuta se l'INPS non
    riconosce per qualsiasi motivo l'indennità a suo carico".  An unknown
    recognition pays no share either (``SicknessEpisode.inps_recognized``);
    the episode then has a ``sickness_recognition_unknown`` issue.

    Returns:
        ``rules`` unchanged without an employer share or for a recognised
        illness, else a copy whose employer share is zero.
    """
    if rules.ccnl.employer_share is None or episode.inps_recognized is True:
        return rules
    ccnl = rules.ccnl.model_copy(update={"employer_share": Decimal(0)})
    return replace(rules, ccnl=ccnl)
