"""Ordinary FS fund contribution is conditional on employer coverage.

D.I. 99296/2017 art. 2(2), art. 6(1)(a); INPS circulars 208/2015,
107/2018 and 70/2020 distinguish employer eligibility, ordinary charges
and benefit eligibility.
"""

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.fund.solidarity.coverage.rules import (
    solidarity_coverage_issue,
)
from italian_payroll_engine.inputs import Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_unknown_coverage_does_not_block_executives() -> None:
    """A worker outside the fund needs no employer coverage declaration."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl("trasporto-ferroviario-agens")),
            request=SimpleNamespace(
                employer=EmployerProfile(headcount=Headcount(100)),
                contract_type=Permanent(),
            ),
            worker_category=WorkerCategory.DIRIGENTE,
        ),
    )
    assert solidarity_coverage_issue(ctx) is None
