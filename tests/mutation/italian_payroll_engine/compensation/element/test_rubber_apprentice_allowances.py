"""Art. 2 of the 2025 renewal pays apprentices the contractual minimum only."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

_ID = "gomma-plastica-federazione-gomma-plastica"


@pytest.mark.parametrize(
    ("destination", "levels_below", "pay_level", "substitute"),
    [("F", 2, "H", "33.00"), ("H", 1, "I", "30.00")],
)
def test_only_minimum_is_paid_to_rubber_apprentices(
    destination: str, levels_below: int, pay_level: str, substitute: str
) -> None:
    """The level H or I result substitute is not part of apprentice pay."""
    ccnl = load_ccnl(_ID)
    track = "professionalizzante" if destination == "F" else "professionalizzante_h"
    apprentice = Apprentice(months_elapsed=6, track=track, levels_below=levels_below)
    chain, _ = _resolve_chain(
        ccnl,
        ccnl.level_by_code(destination),
        apprentice,
        date(2026, 1, 1),
        worker=replace(CHAIN_WORKER, category=WorkerCategory.OPERAIO),
        service=CHAIN_SENIORITY,
    )
    assert not chain.allowances
    ordinary, _ = _resolve_chain(
        ccnl,
        ccnl.level_by_code(pay_level),
        Permanent(),
        date(2026, 1, 1),
        worker=replace(CHAIN_WORKER, category=WorkerCategory.OPERAIO),
        service=CHAIN_SENIORITY,
    )
    assert ("GP_PDR_SOSTITUTIVO", Decimal(substitute)) in [
        (a.code, value) for a, value in ordinary.allowances
    ]


def test_quadro_and_cash_allowances_are_excluded_from_apprentices() -> None:
    """No apprentice receives the Q function or cash-handling allowance."""
    ccnl = load_ccnl(_ID)
    for level in ccnl.levels:
        for allowance in level.fixed_allowances:
            if allowance.code in {"GP_PDR_SOSTITUTIVO", "IND_FUN", "GP_CASH"}:
                assert not allowance.apprentices
