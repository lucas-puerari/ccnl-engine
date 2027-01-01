"""The NASpI surcharge in the ``inps_employer`` decision and the issues of a run."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.contribution.naspi.services import (
    run_naspi_surcharge,
)
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import FixedTerm
from tests.unit.italian_payroll_engine.builders import make_domestic_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_domestic_run_excludes_the_renewal_increase() -> None:
    """Two renewals leave the domestic surcharge at 1.4%, not 2.4%."""
    rules = make_domestic_year_rules()
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                contract_type=FixedTerm(renewals=2, naspi_exclusion=NaspiExclusion.NONE)
            ),
            contract=SimpleNamespace(year_rules=rules),
            worker_category=None,
        ),
    )
    surcharge = run_naspi_surcharge(ctx)
    assert (surcharge.rate, surcharge.renewals, surcharge.missing_fact) == (
        Decimal("0.014"),
        0,
        None,
    )
