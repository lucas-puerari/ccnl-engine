"""Assurance of a CCNL ruleset, built from its identity and verification.

The single builder used both by a payroll run, to report the CCNL it read,
and by the engine catalog, to inspect a CCNL before any run, so the two can
never disagree.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.ruleset.assurance.models import (
    AssuranceAxes,
    RulesetAssurance,
    RulesetKind,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

__all__ = ["ccnl_axes", "ccnl_ruleset_assurance"]


def ccnl_axes(ccnl: CCNL) -> AssuranceAxes:
    """Return what ``ccnl.verification`` compared the payslips with.

    Returns:
        The axes of the CCNL.
    """
    verification = ccnl.verification
    return AssuranceAxes(
        externally_compared=verification.verified_cases > 0,
        program_compared=verification.generated_cases > 0,
    )


def ccnl_ruleset_assurance(ccnl: CCNL) -> RulesetAssurance | None:
    """Return the assurance of the ruleset of ``ccnl``.

    Readiness and the next review date come from
    ``ccnl.verification``, the only place a reviewer records them.

    Returns:
        The assurance, or ``None`` when the CCNL records no ruleset
        identity.
    """
    if ccnl.ruleset is None:
        return None
    return RulesetAssurance(
        identity=ccnl.ruleset,
        kind=RulesetKind.CCNL,
        readiness=ccnl.verification.readiness,
        review_due=ccnl.verification.review_due,
        axes=ccnl_axes(ccnl),
    )
