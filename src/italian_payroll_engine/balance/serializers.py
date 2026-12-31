"""JSON form of a :class:`~italian_payroll_engine.balance.models.PeriodState`.

A state persisted between runs is plain JSON: the tagged tree of
:mod:`italian_payroll_engine.codec.serializers`, where every value is written
with a tag that names its type, next to the schema version of the state.
The rest of the envelope (who produced the state, the migrations it went
through) belongs to :mod:`italian_payroll_engine.balance.persistence.serializers`:
this codec writes it as given and hands it back unread.  Reading checks
only the schema: a state of an earlier schema, back to
:data:`FIRST_SCHEMA_VERSION`, is brought to the current one by the
:data:`STATE_MIGRATIONS` before it is decoded.  Types are named by
:data:`STATE_TYPES`, an explicit registry, and rebuilt through their
constructors, so every invariant of the state is checked again.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, NamedTuple, NoReturn

from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    RegimeCapAccount,
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.balance.persistence.migration.services import (
    FIRST_SCHEMA_VERSION,
    STATE_MIGRATIONS,
    StateMigration,
)
from italian_payroll_engine.balance.termination.models import TerminationState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.codec.serializers import encode, loads, reject
from italian_payroll_engine.codec.tree.serializers import read_tree
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from italian_payroll_engine.sickness.agricultural.inputs import AgriculturalDays
from italian_payroll_engine.sickness.base.inputs import (
    InpsSicknessBase,
    SpettacoloSicknessBase,
)
from italian_payroll_engine.sickness.models import SeriousIllnessKind, SicknessEpisode
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.tax_credit.account.models import (
    SommaEsenteAccount,
    TrattamentoAccount,
    UlterioreDetrazioneAccount,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Installment,
    Form730Kind,
)
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

__all__ = [
    "FIRST_SCHEMA_VERSION",
    "STATE_MIGRATIONS",
    "STATE_TYPES",
    "DecodedState",
    "StateMigration",
    "migrate_state",
    "period_state_from_json",
    "period_state_to_json",
    "reject_state",
]

_FEATURE = "period_state"
_SUBJECT = "the persisted state"

#: Every type a persisted state may contain, keyed by the tag it is written
#: with.  The tag is the class name, independent of the module that defines
#: it, so moving a class does not change the persisted form.
STATE_TYPES: Mapping[str, type] = MappingProxyType({
    cls.__name__: cls
    for cls in (
        AgriculturalDays,
        DeferredShortfall,
        EarningsYtd,
        EmploymentAccrualState,
        EmploymentObligations,
        EmploymentSpell,
        ExtraMonthKind,
        ExtraMonthWindow,
        Form730Installment,
        Form730Kind,
        FringeYtd,
        InpsBaseYtd,
        InpsSicknessBase,
        LeaveAccount,
        LeaveBalance,
        LeaveBucket,
        PayrollRunId,
        PaymentId,
        PeriodState,
        RecoveryObligation,
        RecoveryPlan,
        RegimeCapAccount,
        RunKind,
        SeriousIllnessKind,
        SicknessEpisode,
        SommaEsenteAccount,
        SpettacoloSicknessBase,
        SurtaxComponent,
        SurtaxObligation,
        TaxCashState,
        TaxYtd,
        TerminationState,
        TfrAdvancePaid,
        TfrQuotaYtd,
        TrattamentoAccount,
        UlterioreDetrazioneAccount,
        WithheldToDate,
        WithholdingShortfall,
    )
})


_NAMES: Mapping[type, str] = MappingProxyType({
    cls: name for name, cls in STATE_TYPES.items()
})


class DecodedState(NamedTuple):
    """A state read by :func:`period_state_from_json`, with its envelope.

    Attributes:
        state: The state, migrated to the current schema.
        schema_version: Schema version the text was written with.
        envelope: The keys of the text other than ``schema_version`` and
            ``state``, unread.
    """

    state: PeriodState
    schema_version: int
    envelope: dict[str, Any]


def period_state_to_json(state: PeriodState, *, envelope: Mapping[str, Any]) -> str:
    """Return ``state`` as JSON text, with its schema version and ``envelope``.

    Returns:
        The JSON text of the state.

    Raises:
        TypeError: When ``state`` holds a type outside :data:`STATE_TYPES`
            (a defect of the registry), or ``envelope`` names
            ``schema_version`` or ``state``.
    """
    clash = sorted(set(envelope) & {"schema_version", "state"})
    if clash:
        msg = f"the envelope of a state cannot name {clash}"
        raise TypeError(msg)
    payload = {
        **envelope,
        "schema_version": PeriodState.SCHEMA_VERSION,
        "state": encode(state, _NAMES),
    }
    return json.dumps(payload, sort_keys=True)


def period_state_from_json(text: str) -> DecodedState:
    """Return the state written by :func:`period_state_to_json`, with its envelope.

    The state of an earlier schema is migrated to the current one first.

    A text that is not such JSON or whose schema version is not an integer
    from :data:`FIRST_SCHEMA_VERSION` to the current one raises
    :class:`~italian_payroll_engine.errors.InvalidInputError` with no field; so does a
    migration that rejects the tree.  The first node of the state that is
    malformed, names a type outside :data:`STATE_TYPES` or is rejected by
    its constructor raises it with its path, e.g.
    ``"PeriodState.accrual.inps_bases[0]"``, as field.

    Returns:
        The state, its invariants checked by its constructors, the schema
        it was written with and the rest of its envelope.
    """
    payload = loads(text, subject=_SUBJECT, feature=_FEATURE)
    schema = _schema_version(payload)
    try:
        tree = migrate_state(payload.get("state"), schema)
    except (ArithmeticError, LookupError, TypeError, ValueError) as exc:
        reject_state(f"the state cannot be migrated: {exc}")
    state, errors = read_tree(
        tree, "PeriodState", types=STATE_TYPES, subject=_SUBJECT, feature=_FEATURE
    )
    if errors:
        raise errors[0]
    if not isinstance(state, PeriodState):
        reject_state("the state is not a PeriodState")
    envelope = {
        k: v for k, v in payload.items() if k not in {"schema_version", "state"}
    }
    return DecodedState(state, schema, envelope)


def migrate_state(
    tree: object,
    version: int,
    *,
    migrations: Mapping[int, StateMigration] = STATE_MIGRATIONS,
    target: int = PeriodState.SCHEMA_VERSION,
) -> object:
    """Return the state tree of schema ``version`` brought to ``target``.

    Each step of ``migrations`` from ``version`` up to ``target`` is applied
    in order; a tree already of ``target`` is returned as it is.  A step
    missing from ``migrations`` is a defect of the registry and raises
    ``KeyError``.

    Returns:
        The state tree of schema ``target``.
    """
    for step in range(version, target):
        tree = migrations[step](tree)
    return tree


def _schema_version(payload: dict[str, Any]) -> int:
    found = payload.get("schema_version")
    if type(found) is not int:
        reject_state(f"schema_version {found!r} is not an integer")
    if found > PeriodState.SCHEMA_VERSION:
        reject_state(
            f"schema_version {found}, newer than {PeriodState.SCHEMA_VERSION}: "
            "a state written by a later engine is read by that engine"
        )
    if found < FIRST_SCHEMA_VERSION:
        reject_state(
            f"schema_version {found}, older than {FIRST_SCHEMA_VERSION}: the "
            "state is recomputed or imported as opening balances, not read"
        )
    return found


def reject_state(reason: str) -> NoReturn:
    (
        """Raise the :class:`~italian_payroll_engine.errors.InvalidInputError`"""
        """ of a persisted state.

    The error carries ``reason`` and no field.
    """
    )
    reject(_SUBJECT, reason, feature=_FEATURE)
