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

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.supplementary.rules import (
    supplementary_hours,
    supplementary_tfr,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_OPERAIO = Employment(
    ccnl_id="edilizia-ance",
    level_code="1",
    category=WorkerCategory.OPERAIO,
    seniority=new_hire(),
    pension_fund=NoPensionFund(),
    contract_type=Permanent(),
    weekly_hours=WeeklyHours(Decimal(20)),
    full_time_weekly_hours=WeeklyHours(Decimal(40)),
)


def _run(kind: OvertimeKind | None) -> PeriodResult:
    events = (
        ()
        if kind is None
        else (OvertimeEvent(date(2026, 1, 15), Decimal(10), kind=kind),)
    )
    return regular_period(
        employment=_OPERAIO,
        events=events,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal("86.5")),
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


def _extra_quota(result: PeriodResult) -> Decimal:
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    base = (Decimal(str(tfr.inputs["base"])) / Decimal("13.5")).quantize(
        Decimal("0.01")
    )
    return Decimal(str(tfr.inputs["quota"])) - base


@pytest.mark.parametrize(
    ("kind", "riposi", "cassa"),
    [
        (None, "39.09", "146.10"),
        (OvertimeKind.SUPPLEMENTARY, "44.52", "166.37"),
        (OvertimeKind.WEEKDAY, "39.09", "146.10"),
    ],
    ids=["none", "supplementary", "overtime"],
)
def test_supplementary_hours_join_the_percentages(
    kind: OvertimeKind | None, riposi: str, cassa: str
) -> None:
    """Only the supplementary hours count, at 1.20 each."""
    result = _run(kind)

    assert _item(result, "riposi_annui_") == Decimal(riposi)
    assert _item(result, "cassa_edile_2") == Decimal(cassa)


def test_supplementary_compensation_enters_the_tfr() -> None:
    """The quota adds the compensation over 13.5, not an overtime's."""
    assert _extra_quota(_run(None)) == 0
    assert _extra_quota(_run(OvertimeKind.WEEKDAY)) == 0
    assert _extra_quota(_run(OvertimeKind.SUPPLEMENTARY)) == Decimal("8.12")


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
