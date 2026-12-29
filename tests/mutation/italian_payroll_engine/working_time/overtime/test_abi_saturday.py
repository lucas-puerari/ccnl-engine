"""ABI art. 114 c. 15: Saturday overtime at 30% on the 'retribuzione annua'.

Testo coordinato FABI (sha256
4d92bc5226736682ddb1eedfaf7940df989fdc3cbbd99d0fa6347fd91979a933), PDF p.
152: "paga oraria calcolata secondo il comune criterio (1/360 della
retribuzione annua per ogni giornata diviso 7,4) [...] 30% nel giorno di
sabato"; art. 102, p. 142, lists the stipendio, the scatti and the indennità
as the trattamento economico. On 2026-03-07: (2000.00 + 49.54) / 204.92 =
10.0017..., the stipendio and the scatti together; a weekday keeps 25%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_ABI = load_ccnl("bancari-abi")
_SATURDAY = date(2026, 3, 7)


@pytest.mark.census("bancari-abi")
@pytest.mark.parametrize(
    ("kind", "code", "supplement"),
    [
        (OvertimeKind.SATURDAY, "OT_SABATO", "0.30"),
        (OvertimeKind.WEEKDAY, "OT_DIURNO", "0.25"),
    ],
)
def test_saturday_overtime_takes_thirty_percent(
    kind: OvertimeKind, code: str, supplement: str
) -> None:
    """The Saturday band pays 30%, a weekday the 25%."""
    event = OvertimeEvent(_SATURDAY, Decimal(2), kind=kind)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(_ABI, 2026, "3A4"))
    assert rate.band is not None
    assert rate.band.code == code
    assert rate.supplement == Decimal(supplement)


def test_the_hourly_base_counts_the_scatti() -> None:
    """The stipendio and the scatti, over the divisor of 360 x 7,4 / 13."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"), seniority=Decimal("49.54"), allowances=()
    )
    terms = HourlyTerms(ccnl=_ABI, chain=chain, ruleset="ccnl/bancari-abi")
    base = terms.base(_SATURDAY, "OvertimeEvent.hourly_rate", "overtime")
    assert base.components == (
        ("base_salary", Decimal("2000.00")),
        ("seniority", Decimal("49.54")),
    )
    assert base.divisor == _ABI.parameters.hourly_divisor.value_at(_SATURDAY)
