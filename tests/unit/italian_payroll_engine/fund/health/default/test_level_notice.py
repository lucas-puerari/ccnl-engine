"""The levels a fund the employer has to name is told to."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.fund.health.default.policies import (
    ON_STATEMENT,
    fund_notices,
)
from italian_payroll_engine.fund.health.models import ContractualFund


def _fund(levels: tuple[str, ...] | None, provinces: tuple[str, ...] | None) -> object:
    return SimpleNamespace(**{
        **dict.fromkeys(ContractualFund.model_fields),
        "code": "named_fund",
        "on_statement": True,
        "default_paid": False,
        "levels": levels,
        "provinces": provinces,
        "charged_on": lambda _day: None,
    })


@pytest.mark.parametrize(
    ("levels", "provinces", "told"),
    [
        (None, None, True),
        (("Q",), None, True),
        (("4",), None, False),
        (("Q",), ("IT-MI",), True),
        (("Q",), ("IT-RM",), False),
        (("4",), ("IT-MI",), False),
    ],
    ids=["all", "level", "other-level", "both", "other-province", "province-only"],
)
def test_a_fund_is_told_to_its_levels_and_provinces(
    levels: tuple[str, ...] | None, provinces: tuple[str, ...] | None, *, told: bool
) -> None:
    """Both the level and the province of the worker have to be covered."""
    fund = _fund(levels, provinces)
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(parameters=SimpleNamespace(health_funds=(fund,))),
            level=SimpleNamespace(code="Q"),
            tctx=SimpleNamespace(competence=date(2026, 3, 1)),
        ),
        request=SimpleNamespace(
            work_province="IT-MI",
            funds_joined_before=None,
            funds_paid_this_year=None,
            employment_period=None,
            employer=SimpleNamespace(options={}),
        ),
        proration=SimpleNamespace(idle=Decimal(0)),
        run_id="run",
        run_kind=None,
    )

    notices = fund_notices(ctx, (), None, ())  # type: ignore[arg-type]

    assert (ON_STATEMENT in {n.code for n in notices}) is told
