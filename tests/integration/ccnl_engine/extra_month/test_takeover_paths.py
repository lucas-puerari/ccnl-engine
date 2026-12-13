"""The ratei of a takeover agree on every path that computes the extra month.

Commercio level 4 from 1 January 2026, taken over on 31 March with three
ratei of the quattordicesima imported (``ImportedRatei``).  The June
quattordicesima is computed four ways, all to the same amount: the
competence year, the tax year, the next period from May's state and the
single period from that state.

A vertical part time idle in May (``WorkPattern``) accrues nothing in May:
three imported ratei, April and June make five, four with one rateo
already paid.  The idle month was taken out twice, once by the count and
once by the reconciliation of the imported window (review M12).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PeriodInput,
    PeriodResult,
    TaxYearPlan,
)
from ccnl_engine.inputs import (
    ExtraMonthKind,
    ImportedRatei,
    InpsBaseYtd,
    OpeningBalances,
    PaymentId,
    PeriodState,
    WorkPattern,
)
from tests.knowledge.ccnl_engine.builders_configuration import commercio_l4, year

_ENGINE = PayrollEngine.bundled(mode="operational")


def _opening(matured: int, paid: int, weight: int | None) -> PeriodState:
    window = ImportedRatei(
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2026, 3, 31),
        Decimal(matured),
        Decimal(paid),
        weighted=None if weight is None else Decimal(weight),
    )
    return _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=tuple(
                PaymentId.parse(f"2026-0{m}-regular@2026-0{m}-28") for m in (1, 2, 3)
            ),
            inps_bases=(InpsBaseYtd(2026, Decimal(6000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            extra_month_windows=(window,),
        )
    )


def paths(plan: CompetenceYearPlan) -> list[PeriodResult]:
    """Return the quattordicesima of ``plan`` on the four paths.

    Returns:
        Competence year, tax year, next period and single period results.
    """
    runs = _ENGINE.calculate_competence_year(plan).period_results
    i = next(
        i
        for i, r in enumerate(runs)
        if r.run is not None and r.run.run_kind == "fourteenth"
    )
    found, state = runs[i], runs[i - 1].closing_state
    assert found.run is not None
    tax = TaxYearPlan(
        2026, (replace(plan, opening_state=None),), opening_state=plan.opening_state
    )
    cash = next(
        r for r in _ENGINE.calculate_tax_year(tax).period_results if r.run == found.run
    )
    single = _ENGINE.calculate_period(
        PeriodInput(
            run=found.run,
            payment_date=found.payment_date,
            employment=plan.employment_for(found.run, found.payment_date),
            employer=plan.employer,
            facts=plan.facts_for(found.run),
            current_year=plan.current_year,
            prior_year=plan.prior_year,
            opening_state=state,
        )
    )
    return [found, cash, _ENGINE.calculate_next_period(plan, state), single]


_IDLE_MAY = replace(
    commercio_l4(), work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {5})
)


@pytest.mark.parametrize(
    ("paid", "weight", "gross"),
    [
        (0, None, Decimal("743.23")),
        (0, 3, Decimal("743.23")),
        (1, 3, Decimal("594.58")),
    ],
    ids=["weight-unknown", "weight-known", "one-paid"],
)
def test_an_idle_month_after_the_takeover_is_taken_out_once(
    paid: int, weight: int | None, gross: Decimal
) -> None:
    """Five ratei (three imported, April, June), four with one paid, every path."""
    found = paths(year(_IDLE_MAY, opening_state=_opening(3, paid, weight)))

    assert [r.period_gross for r in found] == [gross] * 4
    assert len({r.period_net for r in found}) == 1
