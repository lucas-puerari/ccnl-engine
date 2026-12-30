"""Report incomplete input and cash total declarations together."""

from __future__ import annotations

import json
from dataclasses import fields, is_dataclass, replace
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest.mock import patch

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.closing.services import RunOutcome, closing_state
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.balance.opening.services import opening_state
from italian_payroll_engine.balance.serializers import migrate_state
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.default.policies import INPUT_DEFAULTS
from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome
from tests.integration.italian_payroll_engine.default.test_policies import (
    _defaulted_fields,
)

_SRC = "src/italian_payroll_engine"
_STATES = Path(__file__).parents[1] / "balance" / "persisted_state"
_REQUEST = f"PeriodCalculationRequest ({_SRC}/period/requests.py)"
# These are derived by the adapter or passed by the pipeline, not by callers.
_INTERNAL = {
    "period_id",
    "days_without_commissions",
    "extra_month_accrual",
    "extra_month_settlements",
    "month_segments",
    "plan_accrual_days",
    "uncovered_runs",
    "withholding_schedule",
}
# Imported names that differ from the leaf name of their cash account.
_ALIASES = {
    "fringe.value": "fringe_value",
    "fringe.taxed": "fringe_taxed",
    "tax.irpef": "irpef_withheld",
    "tax.surtax": "surtax_withheld",
    "tax.municipal_advance": "municipal_advance_withheld",
    "work_time_regime.used": "work_time_regime_used",
}
_ACCOUNT_PREFIX = {
    "trattamento": "trattamento",
    "somma_esente": "somma_esente",
    "ulteriore_detrazione": "ulteriore",
}
_CARRY = ("earnings", "fringe", "tax", "work_time_regime")
_ZERO = Decimal(0)
_BALANCE = f"{_SRC}/balance"


def _inputs() -> list[str]:
    """Check every input field has a flat counterpart, forwarding and validation.

    Returns:
        The missing parts of the input declarations.
    """
    owners: tuple[PeriodInput, Employment, PeriodFacts]
    with patch(
        "italian_payroll_engine.period.inputs.PeriodCalculationRequest"
    ) as constructor:
        period = PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 28),
            employment=Employment(
                ccnl_id="example", level_code="example", contract_type=Permanent()
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
        )
        forwarded = constructor.call_args.kwargs
        owners = (period, period.employment, period.facts)
        missing = [item for owner in owners for item in _unchecked_fields(owner)]
    flat = {field.name for field in fields(PeriodCalculationRequest) if field.init}
    public = {
        f.name
        for owner in owners
        for f in fields(owner)
        if f.init and f.name not in {"employment", "facts"}
    }
    missing.extend(f"{name}: missing in {_REQUEST}" for name in public - flat)
    missing.extend(
        f"{name}: missing in PeriodInput.calculation_request ({_SRC}/period/inputs.py)"
        for name in public - forwarded.keys()
    )
    missing.extend(
        f"{name}: missing public owner in PeriodInput, Employment or PeriodFacts"
        for name in flat - public - _INTERNAL
    )
    return missing


def _unchecked_fields(owner: PeriodInput | Employment | PeriodFacts) -> list[str]:
    """Try an invalid value at the public input boundary.

    Returns:
        The fields that did not reject the invalid value.
    """
    cls = type(owner)
    source = f"src/{cls.__module__.replace('.', '/')}.py"
    missing = []
    for field in fields(owner):
        if field.init:
            try:
                replace(owner, **{field.name: object()})  # type: ignore[arg-type]
            except InvalidInputError:
                continue
            missing.append(
                f"{field.name}: missing validation in {cls.__name__} ({source})"
            )
    return missing


def _opening_name(account: str, leaf: str) -> str:
    """Look up the imported name.

    Returns:
        The provider field for a cash account leaf.
    """
    if account in _ACCOUNT_PREFIX:
        return f"{_ACCOUNT_PREFIX[account]}_{leaf}"
    if account == "shortfall":
        return f"{leaf}_shortfall"
    return _ALIASES.get(f"{account}.{leaf}", leaf)


def _close_empty_run(state: PeriodState) -> TaxCashState:
    """Close a run with no monetary movement.

    Returns:
        The closing cash accounts.
    """
    # Seed separately so a missing import cannot hide a missing carry-forward.
    funded = {}
    for name in _CARRY:
        account = getattr(state.cash, name)
        funded[name] = replace(
            account, **{f.name: Decimal(10) for f in fields(account)}
        )
    return closing_state(
        replace(state, cash=replace(state.cash, **funded)),
        RunOutcome(
            tax_year=2026,
            conguaglio=False,
            payment=PaymentId.parse("2026-07-regular@2026-07-27"),
            entries=(),
            period_inps_base=_ZERO,
            amounts=_PeriodAmounts(
                monthly_gross=_ZERO,
                inps_employee=_ZERO,
                inps_employer=_ZERO,
                tfr=TfrAccrual(_ZERO),
                period_irpef=_ZERO,
                period_tratt=_ZERO,
                period_surtax=_ZERO,
                period_taxable=_ZERO,
                period_substitute_tax=_ZERO,
                pdr_eligible=_ZERO,
            ),
            events=_EventTotals(_ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO, _ZERO),
            somma_esente=SommaEsenteOutcome(),
            recovery_plan=None,
            carried=(),
        ),
    ).cash


def _stored_cash() -> tuple[dict[str, Any] | None, dict[str, Any] | None, list[str]]:
    """Check the cash field names in the raw persisted format, before decoding.

    Returns:
        The current and migrated previous cash trees and any file errors.
    """
    schema = PeriodState.SCHEMA_VERSION
    trees: list[dict[str, Any] | None] = []
    missing = []
    for version in (schema, schema - 1):
        path = _STATES / f"schema_{version}.json"
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))["state"]
        except FileNotFoundError:
            missing.append(f"schema {version}: missing frozen state ({path})")
            trees.append(None)
            continue
        try:
            tree: Any = migrate_state(raw, version)
        except (ArithmeticError, LookupError, TypeError, ValueError) as exc:
            missing.append(
                f"schema {version}: failed migration ({_BALANCE}/migrations.py): {exc}"
            )
            trees.append(None)
            continue
        trees.append(tree["fields"]["cash"]["fields"])
    return trees[0], trees[1], missing


def _cash_totals() -> list[str]:
    """Check cash accounts with non-default values.

    Returns:
        Missing import, carry-forward and persistence for cash account leaves.
    """
    balances = fields(OpeningBalances)
    stated = {
        f.name: "full_amount" if f.type == "str | None" else Decimal(10)
        for f in balances
        if f.type in {"Decimal", "Decimal | None", "str | None"}
    }
    if "municipal_advance_withheld" in stated:
        stated["municipal_advance_withheld"] = Decimal(5)
    opened = opening_state(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(15000), _ZERO),),
            recoveries=(),
            surtax_obligations=(),
            payments=(PaymentId.parse("2026-06-regular@2026-06-27"),),
            **stated,  # type: ignore[arg-type]
        )
    )
    closed = _close_empty_run(opened)
    frozen, migrated, missing = _stored_cash()
    for group in fields(TaxCashState):
        account = getattr(opened.cash, group.name)
        if not is_dataclass(account) or group.name in {"conguaglio", "obligations"}:
            continue
        for leaf in fields(account):
            name = _opening_name(group.name, leaf.name)
            value = getattr(account, leaf.name)
            label = f"{name} (cash.{group.name}.{leaf.name})"
            checks = [
                (
                    name in stated,
                    f"in OpeningBalances ({_BALANCE}/opening/provider/services.py)",
                ),
                (
                    name in stated or f"OpeningBalances.{name}" in INPUT_DEFAULTS,
                    f"default policy ({_SRC}/default/fact/policies.py)",
                ),
                (
                    name in stated and value == stated[name],
                    f"import ({_BALANCE}/opening/services.py)",
                ),
                (
                    group.name not in _CARRY
                    or getattr(getattr(closed, group.name), leaf.name) == Decimal(10),
                    f"carry-forward ({_BALANCE}/closing/services.py)",
                ),
                (
                    frozen is None
                    or leaf.name in frozen.get(group.name, {}).get("fields", {}),
                    (
                        f"in {_STATES.name}/schema_{PeriodState.SCHEMA_VERSION}.json"
                        "; check schema bump (balance/models.py)"
                    ),
                ),
                (
                    migrated is None
                    or leaf.name in migrated.get(group.name, {}).get("fields", {}),
                    f"after migration ({_BALANCE}/migrations.py)",
                ),
            ]
            missing.extend(
                f"{label}: missing {place}" for found, place in checks if not found
            )
    return missing


def test_input_and_cash_total_declarations() -> None:
    """Name every missing declaration without running payroll scenarios."""
    missing = []
    for path in _defaulted_fields() - INPUT_DEFAULTS.keys():
        policy = "/fact/policies.py" if path.startswith("OpeningBalances.") else ""
        missing.append(f"{path}: missing default policy ({_SRC}/default{policy})")
    missing.extend(_inputs())
    missing.extend(_cash_totals())
    assert not missing, "Incomplete declarations:\n" + "\n".join(sorted(missing))
