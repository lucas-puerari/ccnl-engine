"""A bundled CCNL with one rule taken out, for the paths of a CCNL without it.

Every bundled CCNL now records a daily quota and sources its seniority, so
the engine paths of a CCNL that lacks them (no partial-month rule, a rule
recorded ``assumed``) run on a copy of a bundled CCNL with the rule removed.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.agreement.facade import CCNL

#: The CCNL the tests degrade.
DEGRADED = "tessile-pmi-uniontessile"


def without_daily_quota(ccnl: CCNL) -> CCNL:
    """Return ``ccnl`` without its absence rules: no daily quota.

    Returns:
        The copy, whose work rules hold no ``absence_rules``.
    """
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(update={"absence_rules": None})
    return ccnl.model_copy(update={"work_rules": work})


def with_assumed_seniority(ccnl: CCNL) -> CCNL:
    """Return ``ccnl`` with its seniority rule recorded ``assumed``.

    Returns:
        The copy, whose seniority provenance has the status ``assumed``.
    """
    increments = ccnl.parameters.seniority_increments
    assert increments.provenance is not None
    provenance = increments.provenance.model_copy(
        update={"status": ProvenanceStatus.ASSUMED}
    )
    parameters = ccnl.parameters.model_copy(
        update={
            "seniority_increments": increments.model_copy(
                update={"provenance": provenance}
            )
        }
    )
    return ccnl.model_copy(update={"parameters": parameters})


def without_overtime_bands(ccnl: CCNL) -> CCNL:
    """Return ``ccnl`` without its overtime bands.

    Returns:
        The copy, whose time supplements hold no overtime band.
    """
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    work = ccnl.work_rules.model_copy(
        update={
            "time_supplements": supplements.model_copy(update={"overtime_bands": ()})
        }
    )
    return ccnl.model_copy(update={"work_rules": work})


class DegradedRepository(BundledKnowledgeRepository):
    """The bundled repository with :data:`DEGRADED` passed through a change."""

    def __init__(self, change: Callable[[CCNL], CCNL]) -> None:
        """Keep the change applied to :data:`DEGRADED` on every load.

        Args:
            change: A function from a CCNL to its degraded copy.
        """
        self._change = change

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the bundled CCNL, degraded when it is :data:`DEGRADED`.

        Returns:
            The CCNL with slug ``ccnl_id``.
        """
        ccnl = super().load_ccnl(ccnl_id)
        return self._change(ccnl) if ccnl_id == DEGRADED else ccnl
