"""What the measure of the increment reads: the sub-sector and the tables.

Chimica E3, June 2026: 1,911.29, and 1,837.29 before the renewal of 2025.  The
fibre sector has tables of its own: 1,853.29, and 1,784.29 before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.renewal_minimum.services import (
    _measured,
)
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_JUNE = date(2026, 6, 1)
_CHIMICA = "chimica-farmaceutica-federchimica"
_RINNOVO = load_variable_pay_rules(2026).rinnovo


def _context(
    ccnl_id: str, level: str, subsector: str | None, *, by_piece: bool | None = None
) -> RunContext:
    ccnl = load_ccnl(ccnl_id)
    paid = next(item for item in ccnl.levels if item.code == level)
    own = paid.base_salary_by_subsector.get(subsector or "", paid.base_salary)
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl,
            level=paid.model_copy(update={"base_salary": own}),
            tctx=SimpleNamespace(competence=_JUNE),
        ),
        request=SimpleNamespace(employer=SimpleNamespace(subsector=subsector)),
        var_pay_rules=SimpleNamespace(rinnovo=_RINNOVO),
        proration=SimpleNamespace(
            hourly=None if by_piece is None else SimpleNamespace(by_piece=by_piece)
        ),
        regular_chain=MonthlyPayChain(
            base=own.value_at(_JUNE), seniority=Decimal(0), allowances=()
        ),
    )
    return cast("RunContext", ctx)


@pytest.mark.parametrize(
    ("by_piece", "increment"), [(False, Decimal("37.00")), (True, None)]
)
def test_only_piece_pay_leaves_the_minimum_increment_unknown(
    *, by_piece: bool, increment: Decimal | None
) -> None:
    """Half of 1911.29 less 1837.29 is 37.00, but not inside a piece tariff."""
    ctx = _context(_CHIMICA, "E3", None, by_piece=by_piece)
    chain = MonthlyPayChain(Decimal("955.65"), Decimal(0), ())
    measured = _measured(ctx, chain, _JUNE)
    assert (measured.minimum, measured.pre_renewal, measured.increment) == (
        Decimal("955.65"),
        Decimal("1837.29"),
        increment,
    )
