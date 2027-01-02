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
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.metadata.models import CCNLMeta

__all__ = ["check_section_role", "check_subsector", "own_levels_text"]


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


def own_levels_text(ccnl: CCNL, subsector: str | None) -> str:
    """Name the levels that exist only in ``subsector``, to end a message.

    Returns:
        ``", whose levels are ['OL1', ...]"``, empty for a sub-sector without
        levels of its own.
    """
    own = [level.code for level in ccnl.levels if subsector in level.subsectors]
    return f", whose levels are {own}" if own else ""


def check_section_role(
    ccnl: CCNL,
    subsector: str | None,
    roles: frozenset[str] | None,
    *,
    higher_duties: bool,
) -> None:
    """Refuse a role of a sub-sector and an employer that does not go with it.

    Without the sub-sector the run would pay the general scale to a worker of
    the section; without the role, the higher duties of the general clause.

    Args:
        ccnl: The CCNL of the run.
        subsector: ``EmployerProfile.subsector``.
        roles: ``Employment.roles``.
        higher_duties: Whether the run has higher duties to price.

    Raises:
        InvalidInputError: When one of the two is stated without the other.
    """
    work = ccnl.work_rules
    sections = {} if work is None else work.subsector_rules
    for code, rules in sections.items():
        role = rules.section_role
        if role is None:
            continue
        held = role in (roles or ())
        if held and subsector != code:
            msg = f"the role {role!r} of {ccnl.meta.ccnl_id} is of the sub-sector "
            msg += f"{code!r}{own_levels_text(ccnl, code)}: state "
            msg += f"EmployerProfile.subsector {code!r}, not {subsector!r}"
            raise InvalidInputError(
                msg, field="EmployerProfile.subsector", feature="employer_facts"
            )
        if higher_duties and not held and subsector == code:
            msg = f"the higher duties of the sub-sector {code!r} have a clause of "
            msg += f"their own: state the role {role!r} in Employment.roles"
            raise InvalidInputError(
                msg, field="Employment.roles", feature="higher_duties"
            )
