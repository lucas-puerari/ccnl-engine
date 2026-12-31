"""Steps that bring a persisted state of a released schema to the current one.

Each bump of :attr:`~italian_payroll_engine.balance.models.PeriodState.SCHEMA_VERSION`
comes with the step from the previous version, so a stored state stays
readable (a test holds every version from the first release).
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any

__all__ = [
    "FIRST_SCHEMA_VERSION",
    "STATE_MIGRATIONS",
    "StateMigration",
]

#: A step of the state tree (the ``state`` value of the JSON) from one schema
#: version to the next.
type StateMigration = Callable[[object], object]

#: The oldest readable state schema, written by the first release, v0.1.0.
FIRST_SCHEMA_VERSION = 30


def _no_net_pay_debt(tree: object) -> object:
    """Add payroll debt to a schema 30 state.

    Returns:
        A copy of the state with a zero payroll debt balance.
    """
    migrated: Any = copy.deepcopy(tree)
    obligations = migrated["fields"]["cash"]["fields"]["obligations"]
    obligations["fields"]["net_pay_debt"] = {"$decimal": "0"}
    return migrated


def _no_ferie_lots(tree: object) -> object:
    """Introduce ferie portions without changing an existing weighted balance.

    Returns:
        A schema 32 copy with no ordered portions or declared hours change.
    """
    migrated: Any = copy.deepcopy(tree)
    leave = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]
    for balance in leave["balances"]["$tuple"]:
        balance["fields"]["hours_lots"] = None
        balance["fields"]["hours_changed"] = False
    return migrated


def _no_nurse_overtime(tree: object) -> object:
    """Introduce the balance for net nurses' overtime taxed separately.

    Returns:
        A schema 33 copy with the new balance set to zero.
    """
    migrated: Any = copy.deepcopy(tree)
    earnings = migrated["fields"]["cash"]["fields"]["earnings"]
    earnings["fields"]["nurse_overtime_taxed"] = {"$decimal": "0"}
    return migrated


#: The step from each schema version to the next, keyed by the version it reads.
#: A bump of :attr:`PeriodState.SCHEMA_VERSION` comes with the step from the previous
#: one, so a stored state stays readable (a test holds every version from the first).
STATE_MIGRATIONS: Mapping[int, StateMigration] = MappingProxyType({
    30: _no_net_pay_debt,
    31: _no_ferie_lots,
    32: _no_nurse_overtime,
})
