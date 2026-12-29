"""The ratei of a takeover agree on every path that computes the extra month.

Commercio level 4 from 1 January 2026, taken over on 31 March with three
ratei of the quattordicesima imported (``ImportedRatei``).  The June
quattordicesima is computed four ways, all to the same amount: the
competence year, the tax year, the next period from May's state and the
single period from that state.

Imported without a weight, the three ratei are paid at the hours of the run
that pays them and the months after at their own (review M11).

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

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PeriodInput,
    PeriodResult,
    TaxYearPlan,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    ExtraMonthKind,
    ImportedRatei,
    InpsBaseYtd,
    OpeningBalances,
    PaymentId,
    PeriodState,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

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


_HALF_FROM_MAY = (
    EmploymentChange(date(2026, 5, 1), weekly_hours=WeeklyHours(Decimal(20))),
)


@pytest.mark.parametrize(
    ("weight", "gross"),
    [(None, Decimal("520.27")), (3, Decimal("743.24"))],
    ids=["weight-unknown", "weight-known"],
)
def test_the_unknown_weight_of_the_import_keeps_what_follows(
    weight: int | None, gross: Decimal
) -> None:
    """Three ratei imported, April full time, May and June at half time.

    Known at full time: 3 + 1 + 0.5 + 0.5 = 5 equivalents, 743.24.  Unknown,
    the imported ratei are paid at the hours of the run that pays them
    (``ImportedRatei.weighted``), the months after at their own:
    3 x 0.5 + 1 + 0.5 + 0.5 = 3.5 equivalents, 520.27, on every path.  The
    unknown weight was spread over the months after the import (review M11).
    """
    plan = year(
        commercio_l4(), opening_state=_opening(3, 0, weight), changes=_HALF_FROM_MAY
    )
    found = paths(plan)

    assert [r.period_gross for r in found] == [gross] * 4
    assert len({r.period_net for r in found}) == 1


@pytest.mark.parametrize(
    ("weight", "gross"),
    [(3, Decimal("594.58")), (None, Decimal("445.95"))],
    ids=["weight-known", "weight-unknown"],
)
def test_a_liquidated_rateo_takes_its_own_weight_with_it(
    weight: int | None, gross: Decimal
) -> None:
    """Three ratei imported, one already paid, half time from May (review M14).

    Known at full time: the paid rateo weighed 1, so the five left of 6 ratei
    weighing 5 weigh 4, 594.58 (not 5 x 5/6 = 4.17 equivalents).  Unknown:
    the two left of the import at the paying run's half time, 2 x 0.5 + 1 +
    0.5 + 0.5 = 3 equivalents, 445.95.  Every path agrees.
    """
    plan = year(
        commercio_l4(), opening_state=_opening(3, 1, weight), changes=_HALF_FROM_MAY
    )

    found = paths(plan)
    assert [r.period_gross for r in found] == [gross] * 4
