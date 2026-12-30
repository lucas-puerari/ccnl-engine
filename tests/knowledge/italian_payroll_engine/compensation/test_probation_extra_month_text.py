"""Final installments under the signed probation and additional-month clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodInput,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult


def _twelfths(result: PeriodResult) -> list[Decimal]:
    """Read additional-month settlement items.

    Returns:
        The amounts of the thirteenth and fourteenth settlements.
    """
    return [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith(("extra_month_thirteenth", "extra_month_fourteenth"))
    ]


def _decision_amount(
    result: PeriodResult, capability: str, reason: str, key: str
) -> Decimal:
    """Look up the decision of the named calculation.

    Returns:
        The numeric input recorded under the requested key.
    """
    decision = next(
        d
        for d in result.decisions
        if (d.capability, d.reason_code) == (capability, reason)
    )
    return Decimal(str(decision.inputs[key]))


@pytest.mark.census("metalmeccanico-artigianato")
def test_metal_crafts_settlement() -> None:
    """Signed renewal p. 16: level 4, EUR 1656.98 / 12 = 138.08 or zero.

    With EUR 166.02 of leave, the TFR base is 1961.08 or 1823.00.
    Round to whole euros for INPS; subtract employee INPS (9.44%,
    EUR 185.12 or 172.09) to get IRPEF bases of 1775.96 or 1650.91.
    """
    end = date(2026, 3, 31)
    results = [
        commercio_run(
            ccnl_id="metalmeccanico-artigianato",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(
                date(2026, 3, 1), end, probation_until=until
            ),
        )
        for until in (end, end.replace(day=30), None)
    ]
    inside, confirmed, unstated = results
    assert [_twelfths(result) for result in results] == [
        [],
        [Decimal("138.08")],
        [Decimal("138.08")],
    ]
    assert confirmed.period_gross - inside.period_gross == Decimal("138.08")
    for result, tfr, inps, irpef in (
        (inside, "1823.00", "1823.00", "1650.91"),
        (confirmed, "1961.08", "1961.00", "1775.96"),
    ):
        assert _decision_amount(result, "tfr", "accrued", "base") == Decimal(tfr)
        assert _decision_amount(
            result, "tfr", "accrued", "additional_ivs_base"
        ) == Decimal(inps)
        assert _decision_amount(
            result, "irpef", "withheld", "projected_taxable"
        ) == Decimal(irpef)
    assert unstated.period_gross == confirmed.period_gross
    decisions = [
        d
        for d in inside.decisions
        if d.reason_code == "extra_month_not_owed_on_probation_exit"
    ]
    assert len(decisions) == 1
    assert decisions[0].amount == 0
    assert decisions[0].source is not None
    assert decisions[0].source.page == "16"


@pytest.mark.census("metalmeccanico-artigianato")
def test_year_plan_does_not_restore_the_excluded_twelfth() -> None:
    """The signed p. 16 exit exclusion also removes EUR 1656.98 / 12 in a plan."""
    end = date(2026, 3, 31)
    results = [
        PayrollEngine
        .bundled()
        .calculate_competence_year(
            CompetenceYearPlan(
                year=2026,
                employment=Employment(
                    ccnl_id="metalmeccanico-artigianato",
                    level_code="4",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(
                        date(2026, 3, 1), end, probation_until=until
                    ),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
            )
        )
        .period_results
        for until in (end, None)
    ]
    (inside,), (unstated,) = results
    assert _twelfths(inside) == []
    assert _twelfths(unstated) == [Decimal("138.08")]


@pytest.mark.census("legno-lapidei-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("sector", "level", "twelfth"),
    [("legno", "D", "136.64"), ("lapidei", "5", "143.23")],
    ids=["wood", "stone"],
)
def test_wood_and_stone_settlement(sector: str, level: str, twelfth: str) -> None:
    """Arts. 47/47 bis p. 45: EUR 1639.71 or 1718.71 / 12, or zero in trial."""
    end = date(2026, 1, 31)
    results = [
        commercio_run(
            month=1,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
            employment_period=EmploymentPeriod(
                date(2026, 1, 1), end, probation_until=until
            ),
        )
        for until in (end, end.replace(day=30), None)
    ]
    assert [_twelfths(result) for result in results] == [
        [],
        [Decimal(twelfth)],
        [Decimal(twelfth)],
    ]


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_rubber_settlement() -> None:
    """Art. 25 p. 58: (EUR 2021.12 + 37.00) / 12 = 171.51, or zero in trial."""
    end = date(2026, 1, 31)
    results = [
        commercio_run(
            month=1,
            ccnl_id="gomma-plastica-federazione-gomma-plastica",
            level_code="F",
            employment_period=EmploymentPeriod(
                date(2026, 1, 1), end, probation_until=until
            ),
        )
        for until in (end, end.replace(day=30), None)
    ]
    assert [_twelfths(result) for result in results] == [
        [],
        [Decimal("171.51")],
        [Decimal("171.51")],
    ]


@pytest.mark.census("vigilanza-privata-assiv")
def test_vigilanza_keeps_both_twelfths() -> None:
    """Replacement trial clause p. 22: level 4, EUR 1418.88 / 12 each."""
    end = date(2026, 3, 31)
    result = commercio_run(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        employment_period=EmploymentPeriod(date(2026, 3, 1), end, probation_until=end),
    )
    assert _twelfths(result) == [Decimal("118.24"), Decimal("118.24")]


@pytest.mark.parametrize(
    ("agreement", "sector", "level", "category", "full_pay"),
    [
        (
            "legno-lapidei-artigianato-confartigianato",
            "legno",
            "D",
            WorkerCategory.OPERAIO,
            "1674.71",
        ),
        (
            "legno-lapidei-artigianato-confartigianato",
            "lapidei",
            "5",
            WorkerCategory.OPERAIO,
            "1762.71",
        ),
        ("gomma-plastica-federazione-gomma-plastica", None, "F", None, "2021.12"),
        ("metalmeccanico-artigianato", None, "4", WorkerCategory.IMPIEGATO, "1677.00"),
        ("metalmeccanico-artigianato", None, "4", WorkerCategory.QUADRO, "1677.00"),
    ],
    ids=["wood", "stone", "rubber", "office", "quadro"],
)
@pytest.mark.parametrize("day", [15, 31])
def test_stated_december_probation_exit(
    agreement: str,
    sector: str | None,
    level: str,
    category: WorkerCategory | None,
    full_pay: str,
    day: int,
) -> None:
    """October through December qualify for three twelfths only if confirmed."""
    end = date(2026, 12, day)
    employer = EmployerProfile(
        headcount=Headcount(20),
        subsector=sector,
        second_level_premium=True if agreement.startswith("gomma-plastica") else None,
    )
    run = PayrollRun.thirteenth(2026, 12)
    for until in (end.replace(day=30), end) if day == 31 else (end,):
        period = EmploymentPeriod(date(2026, 10, 1), end, probation_until=until)
        worker = Employment(
            ccnl_id=agreement,
            level_code=level,
            category=category,
            contract_type=Permanent(),
            employment_period=period,
        )
        single = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=run,
                employer=employer,
                employment=worker,
                payment_date=date(2026, 12, 27),
            )
        )
        planned = (
            PayrollEngine
            .bundled()
            .calculate_competence_year(
                CompetenceYearPlan(year=2026, employment=worker, employer=employer)
            )
            .period_results
        )
        expected = (
            (Decimal(full_pay) / 4).quantize(Decimal("0.01")) if until < end else 0
        )
        assert single.period_gross == expected
        extra = [p for p in planned if p.run == run]
        if day == 15:
            assert not extra
            assert not _twelfths(planned[-1])
            decision = _probation_denial(planned[-1])
            assert decision.source == _probation_denial(single).source
            assert decision.amount == 0
        else:
            (planned_extra,) = extra
            assert planned_extra.period_gross == expected
            if until == end:
                assert _probation_denial(planned_extra) == _probation_denial(single)


def _probation_denial(result: PeriodResult) -> CalculationDecision:
    """Find the probation decision.

    Returns:
        The sourced decision excluding the thirteenth.
    """
    return next(
        d
        for d in result.decisions
        if d.reason_code == "extra_month_not_owed_on_probation_exit"
    )
