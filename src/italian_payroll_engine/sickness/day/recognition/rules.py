"""The sick pay of an illness INPS has or has not recognised."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import _Day
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["denied_day", "recognised_share", "unrecognised"]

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
    if rules.indemnity_additions is not None and episode.inps_recognized is True:
        rules = replace(rules, additions_recognised=True)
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
        ccnl_rate=None,
    )


def _whole(rules: SickPayRules) -> bool:
    """Whether the holiday clause pays the whole day of a denied sickness.

    Returns:
        ``True`` for a holiday target marked ``when_denied="whole"``.
    """
    holiday = rules.ccnl.holiday
    return holiday is not None and holiday.when_denied == "whole"


def denied_day(day: _Day, index: int, on: date, rules: SickPayRules) -> _Day:
    """Return the treatment of a day, after a denial of INPS.

    A CCNL may owe the integration for a recognised illness only
    (:attr:`.SicknessRules.integration_follows_indemnity`).  Turismo art. 228
    c. 4: "L'integrazione non è dovuta se l'INPS non riconosce per qualsiasi
    motivo l'indennità a suo carico"; c. 5 leaves the first waiting day to the
    worker unless "la malattia sia riconosciuta" past the third day.
    Industria turistica arts. 212 and 248 (travel firms, entertainment) and
    Turismo Confesercenti art. 412 c. 2 (travel agencies) owe none of the waiting
    days (:attr:`.SicknessRules.waiting_days_follow_indemnity`).  The pay of a
    holiday in the absence is not an integration (art. 127 c. 4: "una giornata
    di retribuzione"): the employer owes the whole of it, as where the holiday
    clause says so (:attr:`.SicknessHoliday.when_denied`).  A worker INPS does
    not insure (the impiegati of the industry) has no indemnity to deny: the
    treatment stays.

    Args:
        day: The treatment as if INPS had recognised the illness.
        index: Episode day index.
        on: The date of the day.
        rules: The INPS and CCNL rules, marked ``inps_denied`` by a denial.

    Returns:
        ``day`` without a denial; else the whole target on a holiday the CCNL
        pays whole; nothing after the waiting period and on its first day, or
        on the whole of it, for a CCNL whose integration follows the
        indemnity; the treatment of :func:`unrecognised` otherwise.
    """
    if not rules.inps_denied:
        return day
    own = unrecognised(day)
    follows = rules.ccnl.integration_follows_indemnity
    if on in rules.holidays and own.worker_rate and (follows or _whole(rules)):
        return replace(own, worker_rate=day.worker_rate)
    if not follows or rules.inps_cover is False:
        return own
    first = index == 1 and rules.ccnl.carenza_first_day_min_days is not None
    waiting = index <= rules.inps.carenza_days
    if first or not waiting or rules.ccnl.waiting_days_follow_indemnity:
        return replace(own, worker_rate=_ZERO)
    return own
