"""One payroll history across single runs, both year plans and persisted states."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodInput,
    PeriodResult,
    TaxYearPlan,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    InpsBaseYtd,
    OpeningBalances,
    PaymentId,
    PayrollRunId,
    PeriodState,
    Permanent,
    StateOrigin,
    TfrQuotaYtd,
    stored_closing_state,
    stored_imported_state,
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.results import TOTALS, BlockerCode, result_to_json

_ENGINE = PayrollEngine.bundled()
_CENT = Decimal("0.01")
_ZERO = Decimal(0)


def _plan(
    ccnl_id: str = "commercio-confcommercio", level: str = "4"
) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50), provincial_pay_element=False),
    )


def _import_march() -> PeriodState:
    """Import two paid runs and explicit zero opening accounts.

    Returns:
        The provider's March opening state.
    """
    imported = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            payments=tuple(
                PaymentId.parse(f"2026-{month:02d}-regular@2026-{month:02d}-28")
                for month in (1, 2)
            ),
            inps_bases=(InpsBaseYtd(2026, own=Decimal(3568), other_employers=_ZERO),),
            gross=Decimal("3567.50"),
            taxable=Decimal("3219.38"),
            inps_employee=Decimal("348.12"),
            irpef_withheld=Decimal(150),
            recoveries=(),
            surtax_obligations=(),
            tfr_quotas=(TfrQuotaYtd(2026, Decimal("246.42")),),
            leave_balances=(),
        )
    )
    stored = stored_imported_state(imported)
    assert stored.producer.origin is StateOrigin.OPENING_BALANCES
    assert stored.producer.bundle_version is None
    assert stored_state_from_json(stored_state_to_json(stored)) == stored
    return imported


def _snapshot(result: PeriodResult) -> tuple[object, ...]:
    """Read a payment's public totals, balances, progressives and blockers.

    Returns:
        A comparable snapshot of the payment.
    """
    return (
        tuple(read(result) for read in TOTALS.values()),
        result.closing_state,
        result.leave_balances,
        result.progressives,
        result.blockers,
        result.is_payable,
    )


def _export_matches(result: PeriodResult) -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(result_to_json(result))
    assert payload["derived"]["is_payable"] == result.is_payable
    assert len(payload["derived"]["blockers"]["$tuple"]) == len(result.blockers)
    fields = payload["derived"]["progressives"]["fields"]
    assert fields["gross"] == {"$decimal": str(result.progressives.gross)}
    assert fields["tfr_accrued"] == (
        None
        if result.progressives.tfr_accrued is None
        else {"$decimal": str(result.progressives.tfr_accrued)}
    )
    assert payload["result"]["fields"]["closing_state"]["$type"] == "PeriodState"
    return payload


def _chain(
    plan: CompetenceYearPlan,
    expected: tuple[PeriodResult, ...],
    opening: PeriodState,
    *,
    persist: bool,
) -> tuple[PeriodResult, ...]:
    state = opening
    results: list[PeriodResult] = []
    for index, template in enumerate(expected):
        if persist and index == len(expected) // 2:
            stored = stored_closing_state(results[-1])
            reread = stored_state_from_json(stored_state_to_json(stored))
            assert reread == stored
            state = reread.state
        assert template.run is not None
        future = []
        for later in expected[index + 1 :]:
            assert later.run is not None
            future.append(
                PaymentId(PayrollRunId.parse(later.run.run_id), later.payment_date)
            )
        request = PeriodInput(
            run=template.run,
            payment_date=template.payment_date,
            employment=plan.employment,
            employer=plan.employer,
            opening_state=state,
            planned_payments=tuple(future),
        )
        result = _ENGINE.calculate_period(request)
        results.append(result)
        state = result.closing_state
    return tuple(results)


@pytest.mark.parametrize("scenario", ["full", "gap", "imported"])
def test_history_is_continuous_across_public_apis_and_export(scenario: str) -> None:
    """Compare each payment, not just annual totals or ledger self-reconciliation."""
    plan = _plan(
        "universita-tecnologi-aran" if scenario == "gap" else "commercio-confcommercio",
        "TECNOLOGO" if scenario == "gap" else "4",
    )
    opening = _import_march() if scenario == "imported" else PeriodState.zero()
    competence = _ENGINE.calculate_competence_year(replace(plan, opening_state=opening))
    tax = _ENGINE.calculate_tax_year(
        TaxYearPlan(tax_year=2026, competence_years=(plan,), opening_state=opening)
    )
    expected = competence.period_results
    assert tuple(r.run for r in tax.period_results) == tuple(r.run for r in expected)
    if scenario == "full":
        assert len(expected) == 14  # 12 regular + 13th and 14th
    if scenario == "gap":
        missing = tuple(u.payment.run_id for u in competence.uncovered_runs)
        assert missing == tuple(
            PayrollRunId.parse(f"2026-{m:02d}-regular") for m in (1, 2)
        )
        assert tuple(u.payment.run_id for u in tax.uncovered_runs) == missing
        assert (
            sum(b.code is BlockerCode.RUN_NOT_COMPUTED for b in competence.blockers)
            == 2
        )
        opening = replace(opening, uncomputed_runs=missing)
    if scenario == "imported":
        assert expected[0].run is not None
        assert expected[0].run.month == 3
        assert len(expected) == 12
        assert expected[0].progressives.gross > expected[0].period_gross
        assert expected[0].progressives.tfr_accrued is not None
        assert expected[0].progressives.tfr_accrued > _ZERO

    direct = _chain(plan, expected, opening, persist=False)
    resumed = _chain(plan, expected, opening, persist=True)
    for index, group in enumerate(
        zip(direct, expected, tax.period_results, resumed, strict=True)
    ):
        snapshots = [_snapshot(r) for r in group]
        assert snapshots.count(snapshots[0]) == len(snapshots), (scenario, index)
        exports = [_export_matches(result) for result in group]
        assert all(p["derived"] == exports[0]["derived"] for p in exports)
        assert all(
            p["result"]["fields"]["closing_state"]
            == exports[0]["result"]["fields"]["closing_state"]
            for p in exports
        )
        if scenario == "gap":
            assert group[0].closing_state.uncomputed_runs == missing
            assert not group[0].is_payable
    assert direct[-1].closing_state == competence.closing_state == tax.closing_state
    assert competence.blockers == tax.blockers
    for year in (competence, tax):
        derived = json.loads(result_to_json(year))["derived"]
        assert derived["annual_gross"] == {"$decimal": str(year.annual_gross)}
        assert derived["annual_net"] == {"$decimal": str(year.annual_net)}
        assert derived["annual_employer_cost"] == {
            "$decimal": str(year.annual_employer_cost)
        }
        assert (
            derived["blockers"]
            == json.loads(result_to_json(competence))["derived"]["blockers"]
        )

    _check_independent_arithmetic(direct, competence.annual_gross, scenario)


def _check_independent_arithmetic(
    direct: tuple[PeriodResult, ...], annual_gross: Decimal, scenario: str
) -> None:
    """Check gross and TFR without reading the ledger or its reconciliation."""
    assert annual_gross == sum((r.period_gross for r in direct), _ZERO)
    if scenario != "full":
        return
    # Art. 2120: gross / 13.5 minus 0.50% of the whole-euro INPS base;
    # round each component to cents for each payment before summing.
    monthly_quotas = []
    for result in direct:
        base = result.period_gross.quantize(Decimal(1), rounding=ROUND_HALF_UP)
        provision = (result.period_gross / Decimal("13.5")).quantize(
            _CENT, rounding=ROUND_HALF_UP
        )
        withholding = (base * Decimal("0.005")).quantize(_CENT, rounding=ROUND_HALF_UP)
        monthly_quotas.append(provision - withholding)
    assert direct[-1].progressives.tfr_accrued == sum(monthly_quotas, _ZERO)
    assert direct[-1].progressives.gross == sum((r.paid_gross for r in direct), _ZERO)
