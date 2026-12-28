"""Photogravure clauses in signed 2022 PDF pp. 50, 106-107 and 176-177.

For workers already in service on 21 May 2010, art. 108 service starts
on that day: beyond ten years means 21 five-day ferie days in 2026, or
21 / 12 = 1.75 days for a full month. Beyond eighteen years means 25,
or 25 / 12 days in 2029. A compliant ELBA artisan firm can absorb ten
art. 33.1.1 hours: 56 - 10 = 46 annual ROL hours for a day worker.
The 1979 supplement has no national figure in the signed text. A declared
EUR 50 company amount adds EUR 50 to the month; a declared EUR 72
historical award, frozen individually at 30 June 2004, adds EUR 72.
These last two numbers are example caller facts, not national rates.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.inputs import (
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(
    year: int = 2026,
    *,
    roles: frozenset[str] = frozenset(),
    elements: tuple[IndividualElement, ...] = (),
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
        seniority=SeniorityFact(
            months=300 + 12 * (year - 2026),
            as_of=date(year, 3, 1),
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


def _annual(worker: Employment, year: int, bucket: LeaveBucket) -> Decimal:
    result = regular_period(employment=worker, year=year, month=3)
    return next(
        b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
        if b.bucket == bucket
    )


def test_photogravure_2010_leave_clock() -> None:
    """The caller identifies a clerk already in service at 21 May 2010."""
    incumbent = frozenset({"photogravure_in_force_2010"})
    assert _annual(_worker(roles=incumbent), 2026, LeaveBucket.FERIE) == Decimal(21)
    assert _annual(_worker(), 2026, LeaveBucket.FERIE) == Decimal(25)
    assert _annual(
        _worker(roles=incumbent, category=WorkerCategory.OPERAIO),
        2026,
        LeaveBucket.FERIE,
    ) == Decimal(21)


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
