"""The rota of a security guard: working days, rest days.

FEDERDAT art. 89: "25 giorni di lavoro quando si applica il sistema 5 + 1
(cinque giorni di lavoro e un giorno di riposo); 23 giorni di lavoro quando
si applica il sistema 6 + 1 + 1 [...]; 22 giorni [...] 5 + 2".
"""

from __future__ import annotations

from enum import StrEnum

from italian_payroll_engine.validators import parse_enum

__all__ = ["Rota", "check_rota", "roles_with_rota"]

_PATH = "Employment.rota"
_FEATURE = "employment_facts"


class Rota(StrEnum):
    """Days of work and of rest a rota repeats."""

    FIVE_ONE = "5+1"
    SIX_ONE_ONE = "6+1+1"
    FIVE_TWO = "5+2"


def check_rota(value: object) -> Rota | None:
    """Return the rota, parsed.

    Returns:
        The rota, ``None`` when not stated.
    """
    if value is None:
        return None
    return parse_enum(value, Rota, _PATH, feature=_FEATURE)


#: Roles the rotas of the guards stand for, read by the permits of a CCNL.
_ROLES = {Rota.FIVE_ONE: "rota_5_1", Rota.SIX_ONE_ONE: "rota_6_1_1"}


def roles_with_rota(
    roles: frozenset[str] | None, rota: Rota | None
) -> frozenset[str] | None:
    """Return the roles a worker holds, with the one of a rota of guards.

    Only guards work 5+1 and 6+1+1 (ASSIV arts. 76, 77 and 83), so that rota
    alone says which permits are due; 5+2 is of the offices too.

    Returns:
        The roles stated and the code of the rota; ``None`` when neither
        says who the worker is.
    """
    code = None if rota is None else _ROLES.get(rota)
    return roles if code is None else (roles or frozenset()) | {code}
