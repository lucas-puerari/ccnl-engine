"""Defaults of the fixed-term contract."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["FIXED_TERM_DEFAULTS"]

FIXED_TERM_DEFAULTS: Mapping[str, FieldDefault] = {
    "FixedTerm.renewals": requires_fact(
        "inps_employer",
        "employment.contract_type.renewals",
        FactEnforcement.REPORTED,
        "unknown renewals: a run that owes the 0.5-point increase of the NASpI "
        "surcharge per renewal (L. 92/2012 art. 2 c. 28) has a missing_fact "
        "renewals blocker",
    ),
    "FixedTerm.naspi_exclusion": requires_fact(
        "inps_employer",
        "employment.contract_type.naspi_exclusion",
        FactEnforcement.REPORTED,
        "unknown exclusion: a run whose sector charges the NASpI surcharge "
        "(L. 92/2012 art. 2 c. 28-29) has a missing_fact naspi_exclusion "
        "blocker",
    ),
    "FixedTerm.qualifying_years": requires_fact(
        "base_salary",
        "employment.contract_type.qualifying_years",
        FactEnforcement.REPORTED,
        "unknown years: a run that pays an hourly percentage gated by them "
        "(operai agricoli art. 54-bis, from 2027) raises "
        "MissingRequiredFactError; a term passed by the last day counts the "
        "ratei of the extension by the CCNL's clause (Pubblici esercizi "
        "art. 127 c. 3), else the CCNL's own rule; other runs do not read it",
    ),
    "FixedTerm.peak_period": requires_fact(
        "leave",
        "employment.contract_type.peak_period",
        FactEnforcement.REPORTED,
        "unknown cause: a fixed-term contract not stated seasonal "
        "(naspi_exclusion) takes the new-hire ramp of the permits of a CCNL "
        "that spares the seasonal and peak contracts (Pubblici esercizi art. "
        "114 c. 5), the balance marked inexact where the ramp reduces it; a "
        "sickness or a leave of a CCNL that leaves its seasonal workers to INPS "
        "(Turismo art. 178 c. 9) is advanced by the employer, with an "
        "inps_seasonal_payer_unknown notice",
    ),
    "FixedTerm.entry_pay": absence_is_fact("the pay of the level, no entry pay"),
    "FixedTerm.paid_as_permanent": absence_is_fact(
        "the pay the CCNL sets for its fixed-term workers"
    ),
    "FixedTerm.first_term_ends_on": absence_is_fact("the term was never extended"),
    "FixedTerm.planned_months": requires_fact(
        "sickness",
        "employment.contract_type.planned_months",
        FactEnforcement.REPORTED,
        "unknown planned length: a sickness episode of a CCNL that scales the "
        "sick pay and the comporto of a short contract by it (Chimica art. 40 "
        "B-C) raises MissingRequiredFactError; one whose days pass those of the "
        "shortest contract, where the CCNL scales them in direct proportion "
        "(Federmeccanica), has a missing_fact planned_months blocker, and so "
        "from the event a CCNL pays a "
        "short contract less at (Terme art. 44); other runs do not read it",
    ),
    "FixedTerm.term_ends_on": requires_fact(
        "termination_notice",
        "employment.contract_type.term_ends_on",
        FactEnforcement.REPORTED,
        "unknown term: a fixed-term contract ended early under a CCNL that "
        "pays the pay left to the term (Turismo art. 211, Pubblici esercizi "
        "arts. 96-97) has a missing_fact term_ends_on blocker; a fixed-term "
        "worker of a seasonal business whose pay the CCNL raises by the length "
        "of the engagement (Pubblici esercizi art. 95) raises "
        "MissingRequiredFactError; a term passed by the last day counts the "
        "ratei of the extension by the CCNL's clause (Pubblici esercizi "
        "art. 127 c. 3), else the CCNL's own rule; other runs do not read it",
    ),
}
