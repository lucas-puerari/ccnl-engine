"""The choices between contractual funds and the element owed in their place.

A fund with an elemento distinto, its own or another fund's, or one way of a
group, is the employer's choice (``EmployerProfile.contractual_funds``); of a
group the employer pays one way.  A fund not paid owes its own element, or
the element of the fund its ``alternative_in`` names (a code or a group)
when that fund is paid: the element is due "anche in caso di mancata
adesione anche ad uno solo degli Enti" (Unionchimica 2019, ENFEA and ENFEA
Salute), once however many of the funds it stands for are not paid.  A fund
paid by default is a choice only once the employer states its funds.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund

__all__ = ["a_choice", "element_holder", "one_per_group", "paid_codes", "unstated"]


def a_choice(fund: ContractualFund) -> bool:
    """Whether the employer chooses between ``fund`` and something else.

    Returns:
        True when the fund needs ``EmployerProfile.contractual_funds``.
    """
    return (
        fund.alternative is not None
        or fund.alternative_in is not None
        or fund.group is not None
    )


def unstated(
    funds: tuple[ContractualFund, ...], stated: frozenset[str] | None
) -> tuple[ContractualFund, ...]:
    """Return the funds whose choice the employer has to state and does not.

    Returns:
        The choices without a default when the employer states no funds;
        nothing otherwise.
    """
    if stated is not None:
        return ()
    return tuple(f for f in funds if a_choice(f) and not f.default_paid)


def paid_codes(
    funds: tuple[ContractualFund, ...], stated: frozenset[str] | None
) -> frozenset[str]:
    """Return the codes of the funds the employer pays.

    Returns:
        Those it names and those of ``funds`` with nothing in their place;
        when it states none, the funds paid by default too.
    """
    return (stated or frozenset()) | {
        f.code for f in funds if not a_choice(f) or (stated is None and f.default_paid)
    }


def one_per_group(
    funds: tuple[ContractualFund, ...], stated: frozenset[str] | None
) -> tuple[ContractualFund, ...]:
    """Keep one way of each group of alternative funds.

    Returns:
        The ungrouped funds and, of each group, the funds the employer
        names, or its first fund when it names none (or states nothing).
    """
    named = stated or frozenset()
    kept: list[ContractualFund] = []
    for fund in funds:
        if fund.group is None:
            kept.append(fund)
            continue
        members = [f for f in funds if f.group == fund.group]
        chosen = [f for f in members if f.code in named] or members[:1]
        if fund in chosen:
            kept.append(fund)
    return tuple(kept)


def element_holder(
    fund: ContractualFund, funds: tuple[ContractualFund, ...], paid: frozenset[str]
) -> ContractualFund | None:
    """Return the fund whose element an unpaid ``fund`` owes.

    Returns:
        The paid fund holding the element of ``fund`` when ``fund`` is the
        first unpaid fund standing for it, ``None`` for the others; ``fund``
        itself when no paid fund holds its element.
    """
    held_by = fund.alternative_in
    holders = [
        f
        for f in funds
        if f.code in paid and f.alternative is not None and held_by in {f.code, f.group}
    ]
    if held_by is None or not holders:
        return fund
    first = next(f for f in funds if f.code not in paid and f.alternative_in == held_by)
    return holders[0] if first is fund else None
