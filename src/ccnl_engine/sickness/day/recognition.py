"""The sick pay of an illness INPS has or has not recognised."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.day.rules import _Day
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["recognised_share", "unrecognised"]

_ZERO = Decimal(0)


def recognised_share(rules: SickPayRules, episode: SicknessEpisode) -> SickPayRules:
    """Return the rules of ``episode`` as far as INPS has recognised it.

    An illness INPS does not recognise (``inps_recognized`` is ``False``)
    has no INPS indemnity: the rules are marked ``inps_denied``.  An
    employer share is due only for a recognised illness: pubblici esercizi
    art. 250 c. 3 (art. 266 c. 3 for the alberghi diurni): "L'integrazione
    prevista alla lettera b) non è dovuta se l'INPS non riconosce per
    qualsiasi motivo l'indennità a suo carico".  An unknown recognition
    keeps the INPS indemnity and pays no share either; the episode then has
    a ``sickness_recognition_unknown`` issue.

    Returns:
        ``rules`` unchanged for a recognised illness, or an unknown one
        without an employer share; else a copy marked ``inps_denied`` when
        INPS does not recognise it, with a zero employer share when the
        CCNL has one.
    """
    if episode.inps_recognized is False:
        rules = replace(rules, inps_denied=True)
    if rules.ccnl.employer_share is None or episode.inps_recognized is True:
        return rules
    ccnl = rules.ccnl.model_copy(update={"employer_share": _ZERO})
    return replace(rules, ccnl=ccnl)


def unrecognised(day: _Day) -> _Day:
    """Return the treatment of ``day`` without the INPS indemnity.

    INPS pays nothing for an illness it does not recognise; the employer
    keeps paying its own part (the worker rate less the INPS rate) and does
    not take on the share INPS would have paid.

    Returns:
        ``day`` with no INPS rate, not paid by INPS directly, and the
        employer part as the worker rate.
    """
    return replace(
        day,
        inps_rate=_ZERO,
        worker_rate=day.worker_rate - day.inps_rate,
        inps_direct=False,
    )
