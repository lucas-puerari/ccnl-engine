"""Which sub-sectors a run may state for a CCNL.

A sub-sector no rule of the CCNL names is refused: the run would be priced
without the rules the caller expects.  One that has left the CCNL is refused
with the CCNL that governs it now (the pubblici esercizi, in the Turismo text
of 2010 and out of the scope of the renewal of 5 July 2024).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.metadata.models import CCNLMeta

__all__ = ["check_subsector"]


def check_subsector(
    meta: CCNLMeta, subsector: str | None, known: frozenset[str]
) -> None:
    """Refuse a sub-sector the CCNL does not hold.

    Args:
        meta: The metadata of the CCNL of the run.
        subsector: ``EmployerProfile.subsector``.
        known: The sub-sectors the rules of the CCNL name.

    Raises:
        InvalidInputError: When ``subsector`` is stated and not ``known``.
    """
    if subsector is None or subsector in known:
        return
    msg = f"EmployerProfile.subsector {subsector!r} is not a sub-sector of "
    msg += f"{meta.ccnl_id}; "
    other = next((o for o in meta.other_subsectors if subsector in o.subsectors), None)
    if other is None:
        msg += f"expected one of {sorted(known)}"
    else:
        msg += "a business that stands alone in it is under the CCNL "
        msg += f"{other.ccnl_id}, one annexed to an employer of this CCNL states none"
    raise InvalidInputError(
        msg, field="EmployerProfile.subsector", feature="employer_facts"
    )
