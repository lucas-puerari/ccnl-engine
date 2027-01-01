"""What the amounts of a run read from its inputs."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.period.step.input.services import amounts_input
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.types import RunKind
from tests.unit.italian_payroll_engine.builders import run_context


@pytest.mark.parametrize(
    ("kind", "regular", "additional"),
    [
        (RunKind.REGULAR, True, False),
        (RunKind.THIRTEENTH, False, True),
        (RunKind.FOURTEENTH, False, True),
        (RunKind.TERMINATION, False, False),
    ],
)
def test_the_kind_of_run_and_its_tfr_base(
    kind: RunKind, regular: bool, additional: bool
) -> None:
    """TFR base: 2,000 and 50 in kind and 30 of events, less 20 left out."""
    ctx = run_context()
    inp = amounts_input(
        ctx, run_events(ctx).totals, None, None, ivs_ceiling_applies=False
    )

    changed = replace(
        inp,
        run_kind=kind,
        monthly_gross=Decimal(2000),
        in_kind=Decimal(50),
        event_tfr_base=Decimal(30),
        tfr_excluded=Decimal(20),
    )

    assert (changed.regular_run, changed.additional_month) == (regular, additional)
    assert changed.tfr_pay == Decimal(2060)
