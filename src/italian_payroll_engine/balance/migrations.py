"""Steps that bring a persisted state of an earlier schema to the current one.

Each bump of :attr:`~italian_payroll_engine.balance.models.PeriodState.SCHEMA_VERSION`
comes with the step from the previous version, so a stored state stays
readable (a test holds every version from the first).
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
    "tfr_quotas_unknown",
]

#: A step of the state tree (the ``state`` value of the JSON) from one schema
#: version to the next.
type StateMigration = Callable[[object], object]

#: The oldest schema a persisted state is still read from: the first one
#: written, states of earlier engines were not persisted.
FIRST_SCHEMA_VERSION = 14


def tfr_quotas_unknown(tree: object) -> object:
    """Return a state tree of schema 14 as schema 15 reads it.

    Schema 15 counts the TFR the runs accrue per competence year
    (``EmploymentAccrualState.tfr_quotas``).  A state of schema 14 counted
    none: the quotas of the years it closed runs of are not known, so they
    are known from the year after the last of them.

    Returns:
        A copy of ``tree`` whose accrual state knows the quotas from the
        year after its last closed run, or of every year without one.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    runs = accrual["competence_runs"]["$tuple"]
    years = [run["fields"]["year"] for run in runs]
    accrual["tfr_quotas_known_from"] = max(years) + 1 if years else None
    return migrated


def _leave_unknown(tree: object) -> object:
    """Add the leave account to a schema 15 state: unknown, no balance.

    The run that closes the employment pays no residual and blocks.

    Returns:
        The state tree of schema 16.

    Raises:
        TypeError: When the tree has not the shape of a persisted state.
    """
    if not isinstance(tree, dict):
        msg = "a persisted state is a tagged PeriodState"
        raise TypeError(msg)
    accrual = tree["fields"]["accrual"]["fields"]
    leave = {
        "$type": "LeaveAccount",
        "fields": {"balances": {"$tuple": []}, "known": False},
    }
    fields = {**tree["fields"]}
    fields["accrual"] = {
        **tree["fields"]["accrual"],
        "fields": {**accrual, "leave": leave},
    }
    return {**tree, "fields": fields}


def _no_personal_withholdings(tree: object) -> object:
    """Add the personal withholdings of schema 17 to a schema 16 state: none.

    Returns:
        A copy of ``tree`` whose obligations hold no amount withheld to date.
    """
    migrated: Any = copy.deepcopy(tree)
    obligations = migrated["fields"]["cash"]["fields"]["obligations"]
    obligations["fields"]["personal_withholdings"] = {"$tuple": []}
    return migrated


def _no_form730(tree: object) -> object:
    """Add the 730 installments of schema 18 to a schema 17 state: none.

    Returns:
        A copy of ``tree`` whose obligations carry no 730 installment.
    """
    migrated: Any = copy.deepcopy(tree)
    obligations = migrated["fields"]["cash"]["fields"]["obligations"]
    obligations["fields"]["form730"] = {"$tuple": []}
    return migrated


def _no_entry_absences(tree: object) -> object:
    """Add the entry absence days of schema 19 to a schema 18 state: none.

    A state of schema 18 recorded no absence of an entry level counted in
    months of effective service: only its sickness episodes are known.

    Returns:
        A copy of ``tree`` whose accrual state records no entry absence.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    accrual["entry_absence_days"] = {"$tuple": []}
    accrual["entry_absence_hours"] = {"$tuple": []}
    return migrated


def _no_uncomputed_runs(tree: object) -> object:
    """Add the uncomputed runs of schema 20 to a schema 19 state: none.

    A state of schema 19 recorded no run a year calculation left out: a
    year with such runs blocked through its ``run_not_computed`` blockers,
    not through the state.

    Returns:
        A copy of ``tree`` that names no uncomputed run.
    """
    migrated: Any = copy.deepcopy(tree)
    migrated["fields"]["uncomputed_runs"] = {"$tuple": []}
    return migrated


def _extra_month_windows_unknown(tree: object) -> object:
    """Add the extra-month windows of schema 21 to a schema 20 state: unknown.

    A state of schema 20 recorded no ratei per window: the absences of its
    closed runs that suspended the accrual are not known, so the windows are
    known from the first day after the month of its last closed run.

    Returns:
        A copy of ``tree`` with no window, known from that day (or from the
        start when it closed no run).
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    runs = accrual["competence_runs"]["$tuple"]
    months = [(r["fields"]["year"], r["fields"]["month"]) for r in runs]
    known_from = None
    if months:
        year, month = max(months)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        known_from = {"$date": f"{year:04d}-{month:02d}-01"}
    accrual["extra_month_windows"] = {"$tuple": []}
    accrual["extra_month_windows_known_from"] = known_from
    return migrated


def _no_leave_fractions(tree: object) -> object:
    """Add the fraction days of schema 22 to the leave balances of schema 21.

    Schema 21 summed no fractions of month: every balance holds none.

    Returns:
        A copy of ``tree`` whose leave balances hold zero fraction days.
    """
    migrated: Any = copy.deepcopy(tree)
    leave = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]
    for balance in leave["balances"]["$tuple"]:
        balance["fields"]["fraction_days"] = 0
    return migrated


def _windows_unweighted(tree: object) -> object:
    """Add the hours weight of schema 23 to the extra-month windows of schema 22.

    A state of schema 22 recorded no weight: each window takes ``None``, so
    its ratei are paid at the hours of the run that pays them, as before.

    Returns:
        A copy of ``tree`` whose windows hold no weight.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    for window in accrual["extra_month_windows"]["$tuple"]:
        window["fields"]["weighted"] = None
    return migrated


def _certificate_length_unknown(tree: object) -> object:
    """Add unknown certificate end dates to episodes in a schema 23 state.

    Returns:
        A copy with each recorded episode's certificate end unknown.
    """
    migrated: Any = copy.deepcopy(tree)
    episodes = migrated["fields"]["accrual"]["fields"]["sickness_episodes"]["$tuple"]
    for episode in episodes:
        episode["fields"]["certified_until"] = None
    return migrated


def _no_notice_spans(tree: object) -> object:
    """Add the ferie and injury spans of schema 25 to a schema 24 state: none.

    A state of schema 24 kept no ferie or work injury of its closed runs: a
    notice of a later run sees only those of its own run, as before.

    Returns:
        A copy of ``tree`` whose accrual state keeps no span.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    accrual["ferie_spans"] = {"$tuple": []}
    accrual["injury_spans"] = {"$tuple": []}
    return migrated


def _nothing_settled(tree: object) -> object:
    """Add the termination state of schema 26 to a schema 25 state: none.

    A state of schema 25 kept no run that settled the TFR or paid the notice
    indemnity: a later run that states either is not refused, as before.

    Returns:
        A copy of ``tree`` whose termination state names no run.
    """
    migrated: Any = copy.deepcopy(tree)
    migrated["fields"]["termination"] = {
        "$type": "TerminationState",
        "fields": {"tfr_settled_by": None, "notice_paid_by": None},
    }
    return migrated


def _insurer_parts_unknown(tree: object) -> object:
    """Add the insurer ratei and ferie of schema 27 to a schema 26 state.

    Not known: the run that pays the ratei, or in which the ferie are taken,
    withholds nothing of the INPS and INAIL indemnities.

    Returns:
        A copy of ``tree`` whose windows and leave account hold ``None``.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    for window in accrual["extra_month_windows"]["$tuple"]:
        window["fields"]["insurer_ratei"] = None
    accrual["leave"]["fields"]["insurer_ferie"] = None
    return migrated


def _no_renewal_taxed(tree: object) -> object:
    """Add the renewal pay of schema 28 to a schema 27 state: none.

    The trattamento integrativo of the next runs is tested without the
    increments taxed at 5%, as before.

    Returns:
        A copy of ``tree`` whose earnings hold no renewal increment.
    """
    migrated: Any = copy.deepcopy(tree)
    earnings = migrated["fields"]["cash"]["fields"]["earnings"]
    earnings["fields"]["renewal_taxed"] = {"$decimal": "0"}
    return migrated


def _leave_hours_unknown(tree: object) -> object:
    """Add the hours weight of schema 29 to the leave balances of schema 28.

    Returns:
        A copy of ``tree`` whose balances hold ``None``: the days left are
        worth the pay in force, as before.
    """
    migrated: Any = copy.deepcopy(tree)
    leave = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]
    for balance in leave["balances"]["$tuple"]:
        balance["fields"]["hours_twelfths"] = None
    return migrated


def _no_bank_premiums(tree: object) -> object:
    """Add the premiums of the banked hours of schema 30 to a schema 29 state.

    Returns:
        A copy of ``tree`` whose balances hold no premium by kind of overtime,
        and whose episodes hold no certificate that they are one illness.
    """
    migrated: Any = copy.deepcopy(tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    for balance in accrual["leave"]["fields"]["balances"]["$tuple"]:
        balance["fields"]["premium_twelfths"] = None
        balance["fields"]["premium_lots"] = {"$tuple": []}
    for episode in accrual["sickness_episodes"]["$tuple"]:
        episode["fields"]["same_episode_certified_on"] = None
    return migrated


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
    14: tfr_quotas_unknown,
    15: _leave_unknown,
    16: _no_personal_withholdings,
    17: _no_form730,
    18: _no_entry_absences,
    19: _no_uncomputed_runs,
    20: _extra_month_windows_unknown,
    21: _no_leave_fractions,
    22: _windows_unweighted,
    23: _certificate_length_unknown,
    24: _no_notice_spans,
    25: _nothing_settled,
    26: _insurer_parts_unknown,
    27: _no_renewal_taxed,
    28: _leave_hours_unknown,
    29: _no_bank_premiums,
    30: _no_net_pay_debt,
    31: _no_ferie_lots,
    32: _no_nurse_overtime,
})
