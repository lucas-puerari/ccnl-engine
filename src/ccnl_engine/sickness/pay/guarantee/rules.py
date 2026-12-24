"""The sick pay of a worker whose hours a cassa integrazione reduces.

Confapi art. 25 (p. 96): "Fermi restando i limiti di trattamento economico di
malattia", who falls ill "durante un periodo di sospensione o riduzione di
orario di lavoro con ricorso alla cassa integrazione guadagni [...] o di
contratto di solidarietà" has a pay "ad integrazione dell'eventuale
trattamento di malattia a carico dell'INPS [...] fino a raggiungere il medesimo
trattamento globale netto" of the workers in the cassa integrazione.

The limits are the months of the sick pay, as art. 55 uses the words (p. 138):
in the months at half pay too the net to reach is that of the cassa
integrazione, and past them nothing is due.  The other reading, the amount of
the sick pay as a ceiling, pays less in the months at half pay.

INPS pays the illness only when the hours are reduced (circ. 197/2015 par.
1.8).  In a suspension at zero hours "il trattamento di integrazione salariale
sostituisce [...] l'indennità giornaliera di malattia, nonché la eventuale
integrazione contrattualmente prevista" (D.Lgs. 148/2015 art. 3 c. 7).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.sickness.day.rules import SickDayKind
from ccnl_engine.sickness.pay.insurer.rules import inps_share
from ccnl_engine.sickness.pay.month.rules import month_quota

if TYPE_CHECKING:
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.sickness.day.rules import SickDaySegment
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.pay.handlers import EpisodePay
    from ccnl_engine.sickness.term.rules import SicknessTerms

__all__ = ["within_wage_guarantee"]

_ZERO = Decimal(0)
_PAID = (SickDayKind.CARENZA, SickDayKind.INDEMNIFIED)


def _within_limits(segment: SickDaySegment) -> bool:
    """Return whether the CCNL pays the days, in whole or in part.

    Returns:
        ``False`` past the months of its sick pay and past the comporto.
    """
    own = segment.ccnl_rate
    rate = segment.worker_rate if own is None else own
    return segment.kind in _PAID and rate > 0


def _whole_and_insurer(
    pay: EpisodePay, chain: MonthlyPayChain, divisor: Decimal, terms: SicknessTerms
) -> tuple[Decimal, Decimal]:
    """Return the ordinary pay of the days the CCNL pays, and the INPS share.

    Returns:
        The pay had the worker not been ill, gross, and what INPS pays for
        the same days, through the employer or directly.
    """
    whole = insurer = _ZERO
    for segment, unit in zip(pay.segments, pay.units, strict=True):
        if _within_limits(segment):
            quota = month_quota(chain, unit, divisor)
            whole += quota
            insurer += inps_share(segment, quota, pay.inps_base, terms)
    return whole, insurer


def within_wage_guarantee(
    pay: EpisodePay | None, episode: SicknessEpisode, terms: SicknessTerms
) -> EpisodePay | None:
    """Return ``pay`` brought to the net of the reduced hours.

    The pay of the employer bears the contributions of the worker, the
    indemnity of INPS none: the employer owes what is missing to
    ``SicknessEpisode.wage_guarantee_net``, grossed up by the rate of the
    worker, and never more than the pay of the days not ill.  A missed medical
    check still takes its part: the pay it leaves is not raised.

    Returns:
        ``pay`` unchanged without a stated net pay; else with the waiting
        days and the integration that add up to that amount.

    Raises:
        MissingRuleError: When the CCNL has no such clause.
    """
    net, rules = episode.wage_guarantee_net, terms.rules
    chain, quota = terms.chain, terms.quota
    if pay is None or net is None or rules is None or chain is None or quota is None:
        return pay
    owed = rules.ccnl.owed
    if owed is None or not owed.wage_guarantee:
        msg = "the CCNL states no sick pay of its own for a cassa integrazione"
        raise MissingRuleError(msg, as_of=episode.started_on, feature="sickness")
    whole, insurer = _whole_and_insurer(pay, chain, quota.divisor, terms)
    kept = 1 - terms.employee_rate
    ceiling = pay.carenza + pay.integration
    if episode.missed_check_on is None:
        ceiling = max(ceiling, whole - money(insurer / kept))
    due = min(max(money((net - insurer) / kept), _ZERO), ceiling)
    waiting = min(pay.carenza, due)
    return replace(pay, carenza=waiting, integration=due - waiting)
