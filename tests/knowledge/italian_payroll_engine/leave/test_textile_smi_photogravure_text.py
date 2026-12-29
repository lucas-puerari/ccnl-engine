"""Fishing nets transition and photogravure clauses in the signed 2022 PDF.

Fishing nets p. 177 counts service from 21 May 2010 for incumbent
intermediates and employees; photogravure p. 176 allows a compliant ELBA
artisan firm to absorb ten art. 33.1.1 hours: 56 - 10 = 46 annual ROL
hours for a day worker.
The 1979 supplement has no national figure in the signed text. A declared
EUR 50 company amount adds EUR 50 to the month; a declared EUR 72
historical award, frozen individually at 30 June 2004, adds EUR 72.
These last two numbers are example caller facts, not national rates.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(
    year: int = 2026,
    *,
    roles: frozenset[str] = frozenset(),
    elements: tuple[IndividualElement, ...] = (),
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    month: int = 3,
) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
        seniority=SeniorityFact(
            months=300 + 12 * (year - 2026),
            as_of=date(year, month, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=0,
        ),
        roles=roles,
        individual_elements=elements,
        tfr_fund=no_tfr_fund(year),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def _annual(
    worker: Employment, year: int, bucket: LeaveBucket, month: int = 3
) -> Decimal:
    result = regular_period(employment=worker, year=year, month=month)
    return next(
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket == bucket
    )


@pytest.mark.parametrize(
    ("year", "day", "employee", "intermediate"),
    [
        (2020, 21, 20, 20),
        (2020, 22, 21, 20),
        (2022, 21, 21, 20),
        (2022, 22, 21, 21),
        (2028, 21, 21, 21),
        (2028, 22, 25, 21),
        (2030, 21, 25, 21),
        (2030, 22, 25, 25),
    ],
)
def test_fishing_net_2010_leave_clock(
    year: int, day: int, employee: int, intermediate: int
) -> None:
    """At level 3 a day = 1853.17 / 173 x 8 = EUR 85.70.

    T p. 177 counts from 21 May 2010; R pp. 32-33 gives employees
    >10/>18 years and intermediates >12/>20 years, never operai.
    Thus 20/21/25 days are EUR 1714.00/1799.70/2142.50 at the
    rounded EUR 85.70 daily rate (20 x 85.70 = 1714.00).
    """
    rules = load_ccnl("tessile-smi").work_rules
    assert rules is not None
    clerk = rules.leave_rules_by_category[WorkerCategory.IMPIEGATO]
    when = date(year, 5, day)
    assert clerk.annual_days(
        300, when, frozenset({"fishing_net_in_force_2010"})
    ) == Decimal(employee)
    assert clerk.annual_days(
        300, when, frozenset({"fishing_net_intermedio_in_force_2010", "intermedio"})
    ) == Decimal(intermediate)
    assert clerk.annual_days(
        300, when, frozenset({"photogravure_in_force_2010"})
    ) == Decimal(25)
    operai = rules.leave_rules
    assert operai is not None
    assert operai.annual_days(
        300, when, frozenset({"fishing_net_in_force_2010"})
    ) == Decimal(20)


def test_fishing_nets_paid_ferie_in_2026() -> None:
    """The 2010 clerk has 21 days, the intermediate 21, the operaio 20."""
    for roles, category, expected in [
        (frozenset({"fishing_net_in_force_2010"}), WorkerCategory.IMPIEGATO, 21),
        (
            frozenset({"fishing_net_intermedio_in_force_2010", "intermedio"}),
            WorkerCategory.IMPIEGATO,
            21,
        ),
        (frozenset({"fishing_net_in_force_2010"}), WorkerCategory.OPERAIO, 20),
    ]:
        assert _annual(
            _worker(roles=roles, category=category), 2026, LeaveBucket.FERIE
        ) == Decimal(expected)


def test_photogravure_elba_rol() -> None:
    """Only a compliant artisan firm may state the ELBA day-worker role."""
    assert _annual(
        _worker(category=WorkerCategory.OPERAIO), 2026, LeaveBucket.ROL
    ) == Decimal(56)
    eligible = frozenset({"photogravure_elba_day"})
    assert _annual(
        _worker(roles=eligible, category=WorkerCategory.OPERAIO),
        2026,
        LeaveBucket.ROL,
    ) == Decimal(46)
    assert _annual(
        _worker(roles=frozenset({"photogravure_elba_squad"})),
        2026,
        LeaveBucket.ROL,
    ) == Decimal(42)


def test_company_supplement_from_caller() -> None:
    """The confirmed 1979 company agreement has no stated national rate."""
    baseline = regular_period(employment=_worker(), year=2026, month=3)
    supplement = IndividualElement("photogravure_company_supplement", Decimal(50))
    paid = regular_period(
        employment=_worker(elements=(supplement,)), year=2026, month=3
    )
    assert paid.period_gross - baseline.period_gross == Decimal(50)


def test_legacy_production_award_from_caller() -> None:
    """The incumbent's individual amount at 30 June 2004 is a caller fact."""
    baseline = regular_period(employment=_worker(), year=2026, month=3)
    award = IndividualElement("photogravure_2004_award", Decimal(72))
    paid = regular_period(employment=_worker(elements=(award,)), year=2026, month=3)
    assert paid.period_gross - baseline.period_gross == Decimal(72)
