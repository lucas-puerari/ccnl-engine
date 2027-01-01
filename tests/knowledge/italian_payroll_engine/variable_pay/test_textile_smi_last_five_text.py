"""Employer-stated settlements: renewal pp. 26, 33-34 replaced arts. 91-112."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")


def _worker(
    *,
    category: WorkerCategory | None = None,
    roles: frozenset[str] = frozenset(),
) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
        roles=roles,
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def _run(
    amount: str | None = None,
    *,
    tfr: bool = True,
    day: date = date(2026, 4, 25),
    employment: Employment | None = None,
) -> PeriodResult:
    events = (
        (BonusEvent(day, Decimal(amount), tfr_relevant=tfr),)
        if amount is not None
        else ()
    )
    return regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=day.month,
        events=events,
        employment=employment,
    )


def _extra_day_paid(employment: Employment) -> Decimal:
    paid = _run("85.70", employment=employment)
    return paid.period_gross - _run(employment=employment).period_gross


def test_impiegato_extra_ferie_paid_after_employer_approves_cash() -> None:
    """a1 declared reading, R 33: extra day pays 1853.17 / 173 * 8 = 85.70.

    Only the statutory four-week minimum cannot be bought out during service.
    """
    clerk = _worker(category=WorkerCategory.IMPIEGATO)
    assert _extra_day_paid(clerk) == Decimal("85.70")
    assert tfr_quota(_run("85.70", employment=clerk)) > tfr_quota(
        _run(employment=clerk)
    )


def test_intermedio_extra_ferie_paid_after_employer_approves_cash() -> None:
    """a1 declared reading, R 33: extra day is 8 * 1853.17 / 173 = 85.70."""
    intermedio = _worker(roles=frozenset({"intermedio"}))
    assert _extra_day_paid(intermedio) == Decimal("85.70")


def test_repealed_sixth_month_is_not_automatic() -> None:
    """The old cohort bonus is no longer automatic.

    2022 p. 109: only workers already in force on 1 July 1995 got
    27% in the sixth month of maternity absence. At 2025 level-3 ERN
    the old example would be 1798.45 x .27 = 485.58, not 500.36
    (which uses 2026 ERN). Renewal p. 26 abrogates the old note and
    p. 34 has no such bonus. In 2026 no event is generated: April gross
    is 1853.17 + 71.28 for Saturday 25 April = 1924.45.
    """
    assert _run().period_gross == Decimal("1924.45")
    assert not [item for item in _run().pay_items if "cohort" in item.item_id]


@pytest.mark.parametrize("day", [date(2026, 4, 25), date(2026, 5, 1), date(2026, 6, 2)])
def test_cig_holiday_employer_stated_inps_difference(day: date) -> None:
    """a6 R 32: beyond week two, 25 April, 1 May AND 2 June qualify.

    Illustrative normal net holiday EUR 71.28 less EUR 20 INPS net =
    EUR 51.28 net owed. In this example the caller separately states EUR
    51.28 gross equivalent; the engine does not convert net into gross.
    """
    baseline = _run(day=day)
    settled = _run("51.28", day=day)
    assert settled.period_gross - baseline.period_gross == Decimal("51.28")


def test_cig_ordinary_holiday_first_fortnight_requires_declared_top_up() -> None:
    """a6 R 32: 8 December in week two qualifies; in week three it does not.

    At level 3, 1853.17 / 26 = EUR 71.28 gross holiday quota. Illustrative
    normal net EUR 71.28 - EUR 20 INPS = EUR 51.28 employer net; the caller
    separately states EUR 51.28 gross. For a CIG begun before 24 November
    the 8th is outside the first fortnight: no bonus event means EUR 0 extra.
    The engine cannot infer CIG start or net INPS from this run.
    """
    day = date(2026, 12, 8)
    assert _run("51.28", day=day).period_gross - _run(day=day).period_gross == Decimal(
        "51.28"
    )
    assert not [item for item in _run(day=day).pay_items if "_evt" in item.item_id]
