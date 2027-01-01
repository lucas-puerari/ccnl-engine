"""Nurses' overtime eligibility, contribution allocation and withholding."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import EmploymentSector, Permanent
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.integration.italian_payroll_engine.default.builders import _january
from tests.knowledge.italian_payroll_engine.period.builders import CONCIA_D2

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

D = Decimal
_DAY = date(2026, 3, 10)
_EXTRA = OvertimeEvent(_DAY, D(10))
_PUBLIC = Employment(
    "sanita-aran", "PROFESSIONISTI", Permanent(), roles=frozenset({"infermiere"})
)
_PRIVATE = Employment("sanita-privata-aiop-aris", "D", Permanent())
_REQUEST = PeriodInput(
    run=PayrollRun.regular(2026, 3),
    payment_date=date(2026, 3, 28),
    employment=_PUBLIC,
    employer=EmployerProfile(headcount=Headcount(50)),
)


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [
        d for d in result.decisions if d.capability == "nurse_overtime_substitute_tax"
    ]


def test_ssn_net_overtime_and_f24() -> None:
    """The total rounds once to 7.53, including when hours are split."""
    engine = PayrollEngine.bundled()
    base = engine.calculate_period(_REQUEST)
    ordinary = engine.calculate_period(
        replace(
            _REQUEST,
            employment=replace(_PUBLIC, sector=EmploymentSector.PRIVATE),
            facts=PeriodFacts(events=(_EXTRA,)),
        )
    )
    for events in [
        (_EXTRA,),
        (
            replace(_EXTRA, hours=D(5)),
            replace(_EXTRA, hours=D(5), event_date=date(2026, 3, 12)),
        ),
    ]:
        result = engine.calculate_period(
            replace(_REQUEST, facts=PeriodFacts(events=events))
        )
        cash = result.closing_state.cash
        assessed = _decisions(result)
        assert cash.earnings.nurse_overtime_taxed == D("150.58")
        assert cash.earnings.gross - base.closing_state.cash.earnings.gross == D(
            "165.84"
        )
        assert (
            cash.earnings.inps_employee
            == ordinary.closing_state.cash.earnings.inps_employee
            == D("226.69")
        )
        assert cash.earnings.taxable == base.closing_state.cash.earnings.taxable
        assert cash.tax.irpef == base.closing_state.cash.tax.irpef == D("219.64")
        assert ordinary.closing_state.cash.tax.irpef - cash.tax.irpef == D("35.80")
        assert all(d.inputs["f24_ep_code"] == "176E" for d in assessed)
        assert sum(d.amount for d in assessed if d.amount is not None) == D("7.53")
        (f24,) = (
            line
            for line in result.remittance_summary()
            if line.remittance_code == "1069"
        )
        assert f24.amount == D("7.53")


def test_only_the_credit_capacity_test_reads_substitute_income() -> None:
    """The net base is included this month and carried across payment runs."""
    engine = PayrollEngine.bundled()
    march = engine.calculate_period(
        replace(_REQUEST, facts=PeriodFacts(events=(_EXTRA,)))
    )
    april = engine.calculate_period(
        replace(
            _REQUEST,
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 28),
            opening_state=march.closing_state,
        )
    )
    for result in (march, april):
        (credit,) = (
            d for d in result.decisions if d.capability == "trattamento_integrativo"
        )
        assert credit.inputs["substitute_income"] == D("150.58")
        assert D(str(credit.inputs["tested_irpef_gross"])) > D(
            str(credit.inputs["irpef_gross"])
        )


@pytest.mark.parametrize(
    ("declaration", "reason"),
    [
        (None, "private_nurse_overtime_unknown"),
        (False, "nurse_overtime_not_eligible"),
        (True, "requirements_met"),
    ],
)
def test_private_employment_declaration(declaration: bool | None, reason: str) -> None:
    """One combined declaration resolves nurse status and accreditation."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            employment=replace(_PRIVATE, private_nurse_overtime=declaration),
            facts=PeriodFacts(events=(_EXTRA,)),
        )
    )
    (decision,) = _decisions(result)
    assert decision.reason_code == reason
    assert bool(result.closing_state.cash.earnings.nurse_overtime_taxed) is bool(
        declaration
    )
    notices = [
        i for i in result.notices if i.code == "nurse_overtime_eligibility_unknown"
    ]
    assert len(notices) == (1 if declaration is None else 0)
    assert all(
        i.fact is None and "Employment.private_nurse_overtime" in i.message
        for i in notices
    )
    assert all(b.detail != "private_nurse_overtime" for b in result.assurance.blockers)


@pytest.mark.parametrize(
    ("level", "declaration", "notice", "substitute_tax", "irpef"),
    [
        ("D3", None, False, "0.00", "93.37"),
        ("D2", None, True, "0.00", "59.58"),
        ("D2", False, False, "0.00", "59.58"),
        ("D3", True, False, "1.16", "87.87"),
    ],
)
def test_cooperative_overtime_is_payable(
    level: str, declaration: bool | None, notice: bool, substitute_tax: str, irpef: str
) -> None:
    """The signed levels limit notices, and a declaration takes precedence."""
    employment = replace(
        CONCIA_D2,
        ccnl_id="cooperative-sociali",
        level_code=level,
        roles=frozenset(),
        private_nurse_overtime=declaration,
    )
    result = PayrollEngine.bundled().calculate_period(
        _january(employment, events=(OvertimeEvent(date(2026, 1, 15), D(2)),))
    )
    assert result.is_payable
    assert (
        any(n.code == "nurse_overtime_eligibility_unknown" for n in result.notices)
        is notice
    )
    (decision,) = _decisions(result)
    assert decision.amount == D(substitute_tax)
    assert result.closing_state.cash.tax.irpef == D(irpef)


@pytest.mark.parametrize(
    "event",
    [
        NightShiftEvent(_DAY, supplement_amount=D(100)),
        HolidayWorkEvent(_DAY, supplement_amount=D(100)),
        replace(
            _EXTRA,
            kind=OvertimeKind.SUPPLEMENTARY,
            hourly_rate=D(20),
            multiplier=D("1.25"),
        ),
    ],
)
def test_other_pay_is_not_nurses_overtime(
    event: NightShiftEvent | HolidayWorkEvent | OvertimeEvent,
) -> None:
    """A shift premium or supplementary part-time hours do not qualify."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            facts=PeriodFacts(events=(event,)),
        )
    )
    assert not _decisions(result)


@pytest.mark.parametrize(("day", "tax_year"), [(12, "2026"), (13, "2027")])
def test_payment_year_uses_the_january_cutoff(day: int, tax_year: str) -> None:
    """The same December hours can be taxed in either payment tax year."""
    result = PayrollEngine.bundled().calculate_period(
        replace(
            _REQUEST,
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2027, 1, day),
            facts=PeriodFacts(events=(replace(_EXTRA, event_date=date(2026, 12, 4)),)),
        )
    )
    (decision,) = _decisions(result)
    assert decision.inputs["tax_year"] == tax_year
    assert decision.reason_code == "requirements_met"
