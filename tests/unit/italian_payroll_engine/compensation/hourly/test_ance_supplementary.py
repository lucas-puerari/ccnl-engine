"""Edilizia ANCE Art. 78: the supplementary hours of a part-time operaio.

Level 1, January 2026, 20 of 40 weekly hours, 86.5 hours worked: the hourly
elements of the percentages are 6.17 + 2.96 = 9.13.  Ten
supplementary hours paid at the hour and its 20% count 12 hours in the
bases of the riposi annui and of the Cassa Edile accrual: 98.5 hours, base
899.31, riposi 4.95% 44.52, Cassa Edile 18.5% 166.37.  The TFR takes their
compensation, 12 hours at 1,580.23 / 173 = 109.61, over 13.5: 8.12 more quota.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.supplementary.rules import (
    supplementary_hours,
    supplementary_tfr,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext


def test_the_impiegati_take_the_supplementary_band() -> None:
    """Art. 78: 20% on the Art. 44 elements; the bands of the clauses too."""
    work = load_ccnl("edilizia-ance-impiegati").work_rules
    assert work is not None
    assert work.time_supplements is not None
    bands = {
        b.code: b.rate.value_at(date(2026, 1, 1))
        for b in work.time_supplements.overtime_bands
    }
    assert bands["OT_SUPPLEMENTARE"] == Decimal("0.20")
    assert bands["OT_ELASTICA_AUMENTO"] == Decimal("0.20")
    assert bands["OT_CLAUSOLA_FLESSIBILE"] == Decimal("0.10")


def _ctx(spec: object, hourly: object) -> RunContext:
    event = OvertimeEvent(date(2026, 1, 15), Decimal(10), kind=_SUPPL)
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=SimpleNamespace(hourly_pay=spec))
            ),
            proration=SimpleNamespace(hourly=hourly),
            request=SimpleNamespace(events=(event,)),
        ),
    )


_SUPPL = OvertimeKind.SUPPLEMENTARY


@pytest.mark.parametrize(
    ("spec", "hourly"),
    [
        (None, SimpleNamespace(hours=Decimal(80))),
        (
            SimpleNamespace(supplementary_factor=None, percentages=(1,)),
            SimpleNamespace(hours=Decimal(80)),
        ),
        (
            SimpleNamespace(supplementary_factor=Decimal("1.2"), percentages=()),
            SimpleNamespace(hours=Decimal(80)),
        ),
        (SimpleNamespace(supplementary_factor=Decimal("1.2"), percentages=(1,)), None),
        (
            SimpleNamespace(supplementary_factor=Decimal("1.2"), percentages=(1,)),
            SimpleNamespace(hours=Decimal(0)),
        ),
    ],
    ids=["no_hourly_pay", "no_factor", "no_percentages", "no_basis", "no_hours"],
)
def test_no_supplementary_tfr_without_its_terms(spec: object, hourly: object) -> None:
    """Each missing term leaves the quota at zero."""
    assert supplementary_tfr(_ctx(spec, hourly)) == 0


def test_the_weight_multiplies_only_supplementary_hours() -> None:
    """Ten supplementary and five weekday hours at 1.20: twelve."""
    ccnl = SimpleNamespace(
        parameters=SimpleNamespace(
            hourly_pay=SimpleNamespace(supplementary_factor=Decimal("1.2"))
        )
    )
    events = (
        OvertimeEvent(date(2026, 1, 15), Decimal(10), kind=_SUPPL),
        OvertimeEvent(date(2026, 1, 16), Decimal(5)),
    )

    assert supplementary_hours(cast("CCNL", ccnl), events) == Decimal(12)
