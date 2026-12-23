"""Pay elements a CCNL owes by the section of the employer.

A CCNL that carried an older agreement forward can give the employers of
that agreement a section of their own (Logistica, Sezione seconda: the
firms that applied the CCNL of the general warehouses before 29 January
2005) and pay an element at another amount there: the EDR of the workers in
service on 26 January 2011 is EUR 10 at 3rd Super in art. 60 c. 8 and EUR 5
in art. 71 c. 6.  An allowance and the cohort of the seniority increments
name their section with ``legacy_section``; the run keeps those of the
section the employer states (``EmployerProfile.legacy_section_applicable``).
An unstated section keeps the elements of the section in force and leaves
out those of the legacy one, and the run names the missing fact
(:mod:`~ccnl_engine.compensation.legacy_section.services`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Level

__all__ = ["with_section_elements"]


def with_section_elements(ccnl: CCNL, legacy: bool | None) -> CCNL:
    """Return ``ccnl`` with the pay elements of the employer's section.

    Args:
        ccnl: The CCNL of the run.
        legacy: Whether the employer belongs to the legacy section, ``None``
            when it does not say.

    Returns:
        ``ccnl`` without the allowances and the seniority cohort of the
        section the employer is not in; the same object when it has none.
    """
    other = not legacy
    increments = ccnl.parameters.seniority_increments
    cohort = increments.in_service_cohort
    if cohort is not None and cohort.legacy_section is other:
        increments = increments.model_copy(update={"in_service_cohort": None})
        parameters = ccnl.parameters.model_copy(
            update={"seniority_increments": increments}
        )
        ccnl = ccnl.model_copy(update={"parameters": parameters})
    if not any(
        a.legacy_section is other for lv in ccnl.levels for a in lv.fixed_allowances
    ):
        return ccnl
    levels = tuple(_without(level, other) for level in ccnl.levels)
    return ccnl.model_copy(update={"levels": levels})


def _without(level: Level, section: bool) -> Level:
    kept = tuple(a for a in level.fixed_allowances if a.legacy_section is not section)
    return level.model_copy(update={"fixed_allowances": kept})
