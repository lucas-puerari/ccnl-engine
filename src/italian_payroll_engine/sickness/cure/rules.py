"""Pay a cycle of thermal cures by its own rate.

The cycle is no illness of the counts: it reads no earlier episode, no lower
pay of the repeated absences, and the state does not record it for the
comporto of a later one.  The engine does not check that it is the only cycle
of the year (D.L. 463/1983 art. 13 c. 4: fifteen days a year at most).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.sickness.models import SicknessHistory

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["cure_terms"]


def cure_terms(terms: SicknessTerms, episode: SicknessEpisode) -> SicknessTerms:
    """Return the terms ``episode`` is paid with.

    Returns:
        ``terms`` for an illness, or without a CCNL sickness rule; for a
        thermal cure the terms with its rate on every day, up to its days,
        and no other episode.

    Raises:
        MissingRuleError: When the CCNL has no clause on the cures.
    """
    if not episode.thermal_cure or terms.rules is None:
        return terms
    cure = terms.thermal_cure
    if cure is None:
        msg = "the CCNL has no sourced pay of the thermal cures"
        raise MissingRuleError(
            msg,
            as_of=episode.started_on,
            feature="sickness",
            remediation="State the absence without thermal_cure, or as unpaid.",
        )
    ccnl = terms.rules.ccnl.model_copy(
        update={
            "carenza_integration_rate": cure.rate,
            "full_pay_integration_rate": cure.rate,
            "max_duration_days": cure.max_days,
            "cumulation": None,
            "event_pay": None,
            "provenance": cure.provenance,
        }
    )
    return replace(
        terms,
        rules=replace(terms.rules, ccnl=ccnl),
        history=SicknessHistory(),
        rule=terms.rule.replace("sickness_rules", "thermal_cure"),
        source=cure.provenance.location,
    )
