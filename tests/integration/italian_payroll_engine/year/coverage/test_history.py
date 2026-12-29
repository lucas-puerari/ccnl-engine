"""A run a year leaves out has no balances: what depends on them blocks.

The Università tecnologi tables start on 25 February 2026, so January and
February have no base salary.  Both annual APIs set them aside; the state
keeps them in ``uncomputed_runs``, so every later run and the conguaglio
block, the closing state of the conguaglio misses the history, and the
next tax year blocks too, also after the state is written to JSON and read
back without the plan that left the runs out.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun, PeriodInput, TaxYearPlan
from italian_payroll_engine.inputs import (
    PeriodState,
    stored_imported_state,
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.results import BlockerCode
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    EMPLOYER,
    FACTS,
    competence_year,
    regular_run,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine import CompetenceYearPlan, PeriodResult
    from italian_payroll_engine.agreement.models import CCNL

_ENGINE = PayrollEngine.bundled()
_TECNOLOGO = replace(
    CONCIA_D2,
    category=None,
    ccnl_id="universita-tecnologi-aran",
    level_code="TECNOLOGO",
)
_LEFT_OUT = tuple(PayrollRunId(2026, m, RunKind.REGULAR) for m in (1, 2))


def _misses_history(result: PeriodResult) -> bool:
    return any(
        b.code is BlockerCode.MISSING_FACT and b.detail == "opening_state"
        for b in result.blockers
    )


def _competence(
    plan: CompetenceYearPlan, opening: PeriodState | None = None
) -> tuple[PeriodResult, ...]:
    resumed = replace(plan, opening_state=opening)
    return _ENGINE.calculate_competence_year(resumed).period_results


def _tax_year(
    plan: CompetenceYearPlan, opening: PeriodState | None = None
) -> tuple[PeriodResult, ...]:
    tax_plan = TaxYearPlan(
        tax_year=plan.year, competence_years=(plan,), opening_state=opening
    )
    return _ENGINE.calculate_tax_year(tax_plan).period_results


type _Api = Callable[[CompetenceYearPlan, PeriodState | None], tuple[PeriodResult, ...]]
_APIS: dict[str, _Api] = {"competence_year": _competence, "tax_year": _tax_year}


def _reread(state: PeriodState) -> PeriodState:
    # Only the state's content matters here, not its producer.
    stored = stored_imported_state(state)
    return stored_state_from_json(stored_state_to_json(stored)).state


@pytest.mark.parametrize("api", _APIS.values(), ids=_APIS.keys())
def test_the_runs_after_a_month_left_out_and_the_conguaglio_block(
    api: _Api,
) -> None:
    """March to the conguaglio miss January and February; none is payable."""
    results = api(competence_year(employment=_TECNOLOGO), None)
    conguaglio = results[-1]

    assert all(_misses_history(r) for r in results)
    assert not conguaglio.is_payable
    assert conguaglio.closing_state.uncomputed_runs == _LEFT_OUT
    assert not conguaglio.closing_state.history_known
    assert results[0].closing_state.uncomputed_runs == _LEFT_OUT


@pytest.mark.parametrize("api", _APIS.values(), ids=_APIS.keys())
def test_a_year_resumed_from_json_still_misses_the_months_left_out(
    api: _Api,
) -> None:
    """June written to JSON and read back: July to the conguaglio still block."""
    plan = competence_year(employment=_TECNOLOGO)
    june = next(
        r.closing_state
        for r in _competence(plan)
        if r.closing_state.cash.payments[-1].run_id.month == 6
    )
    reread = _reread(june)

    resumed = api(plan, reread)

    assert reread == june
    assert reread.uncomputed_runs == _LEFT_OUT
    assert resumed
    assert all(_misses_history(r) for r in resumed)
    assert not resumed[-1].closing_state.history_known


def test_a_single_payslip_on_a_reread_state_blocks_without_the_plan() -> None:
    """The request names no run left out: the state alone carries them."""
    results = _competence(competence_year(employment=_TECNOLOGO))
    june = _reread(results[3].closing_state)
    july = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 28),
            employment=_TECNOLOGO,
            employer=EMPLOYER,
            facts=FACTS,
            opening_state=june,
        )
    )

    assert _misses_history(july)
    assert july.closing_state.uncomputed_runs == _LEFT_OUT


def test_the_next_tax_year_blocks_until_rebuilt_or_imported() -> None:
    """close_tax_year() keeps the gap; January 2027 of the carried state blocks."""
    closing = _competence(competence_year(employment=_TECNOLOGO))[-1].closing_state
    opening_2027 = _reread(_ENGINE.close_tax_year(closing))
    january = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 1),
            payment_date=date(2027, 1, 28),
            employment=_TECNOLOGO,
            employer=EMPLOYER,
            facts=FACTS,
            opening_state=opening_2027,
        )
    )

    assert opening_2027.uncomputed_runs == _LEFT_OUT
    assert not opening_2027.history_known
    assert _misses_history(january)


class _NoDecemberTables(BundledKnowledgeRepository):
    """Concia with the D2 tables ending on 30 November 2026."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        end = date(2026, 12, 1)
        levels = []
        for level in ccnl.levels:
            if level.code == CONCIA_D2.level_code:
                periods = tuple(
                    p.model_copy(
                        update={"valid_until": end}
                        if p.valid_until is None or p.valid_until > end
                        else {}
                    )
                    for p in level.base_salary.periods
                    if p.valid_from < end
                )
                series = level.base_salary.model_copy(update={"periods": periods})
                level = level.model_copy(update={"base_salary": series})  # noqa: PLW2901
            levels.append(level)
        return ccnl.model_copy(update={"levels": tuple(levels)})


@pytest.mark.parametrize("api", ["competence_year", "tax_year"])
def test_a_conguaglio_before_the_months_left_out_blocks(api: str) -> None:
    """December and its tredicesima are out: November settles the year, and blocks."""
    engine = PayrollEngine(repository=_NoDecemberTables())
    plan = competence_year()
    year = (
        engine.calculate_competence_year(plan)
        if api == "competence_year"
        else engine.calculate_tax_year(
            TaxYearPlan(tax_year=2026, competence_years=(plan,))
        )
    )
    results = year.period_results
    left_out = (
        PayrollRunId(2026, 12, RunKind.REGULAR),
        PayrollRunId(2026, 12, RunKind.THIRTEENTH),
    )

    assert [str(u.payment.run_id) for u in year.uncovered_runs] == [
        str(r) for r in left_out
    ]
    assert not any(_misses_history(r) for r in results[:-1])
    assert _misses_history(results[-1])
    assert results[-1].closing_state.uncomputed_runs == left_out
    assert not results[-1].closing_state.history_known


def test_a_run_closed_is_not_kept_as_uncomputed() -> None:
    """A request naming its own run as left out: the run closes it."""
    march = PayrollRunId(2026, 3, RunKind.REGULAR)
    request = regular_run(1, opening_state=PeriodState.zero()).calculation_request(
        uncovered_runs=(PayrollRunId(2026, 1, RunKind.REGULAR), march)
    )

    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )

    assert result.closing_state.uncomputed_runs == (march,)
