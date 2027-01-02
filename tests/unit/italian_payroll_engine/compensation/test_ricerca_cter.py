"""CTER IV pays only with a stated award."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.fact.roles.validators import uncommon_role_issue
from italian_payroll_engine.inputs import Permanent
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("code", "roles", "amount", "notice"),
    [
        ("IV", None, "0", True),
        ("IV", frozenset(), "0", False),
        ("IV", frozenset({"cter_iv_ivp_awarded"}), "150.00", False),
        ("V", frozenset({"cter_iv_ivp_awarded"}), "0", False),
        ("V", None, "0", False),
    ],
)
def test_only_stated_cter_award_pays(
    code: str, roles: frozenset[str] | None, amount: str, notice: bool
) -> None:
    """The role gates pay; the missing fact does not block the calculation."""
    day = date(2026, 3, 1)
    ccnl = load_ccnl("enti-ricerca-aran")
    level = ccnl.level_by_code(code)
    chain, _ = _resolve_chain(
        ccnl,
        level,
        Permanent(),
        day,
        worker=replace(CHAIN_WORKER, roles=roles or frozenset()),
        service=CHAIN_SENIORITY,
    )
    assert sum(v for a, v in chain.allowances if a.code == "IND_CTER_IVP") == Decimal(
        amount
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(roles=roles, category=None, employment_period=None),
            contract=SimpleNamespace(
                ccnl=ccnl, level=level, tctx=SimpleNamespace(competence=day)
            ),
            chain=chain,
        ),
    )
    issue = uncommon_role_issue(ctx)
    assert (
        issue is not None and "IND_CTER_IVP, 150.00 a month" in issue.message
    ) is notice
    assert issue is None or not issue.blocks
