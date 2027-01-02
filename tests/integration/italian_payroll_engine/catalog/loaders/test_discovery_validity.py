"""The validity window of each contract predicts which runs of 2026 compute.

A scan of the whole bundle: every CCNL, each month of 2026 and each level at
least once while the level is in force.  A run whose competence date the window of
:attr:`ContractSummary.validity` covers must compute; a run outside it may
compute (it reads no rule outside the window) or raise
:class:`~italian_payroll_engine.MissingRuleError` on a date outside the window.  No
other outcome is admitted.  The amounts are not checked here.

The worker is employed with 36 months of seniority, so the runs read the
seniority series too, and with the category that prices them where the
level needs one.
"""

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
    MissingRuleError,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    ContributableHours,
    EarnedIncrements,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import (
    pricing_category,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.catalog import ContractSummary, ValidityWindow

_ENGINE = PayrollEngine.bundled()
_YEAR = 2026
_CONTRACTS = {str(c.ccnl_id): c for c in PayrollEngine.bundled().list_contracts()}
_DOMESTIC = frozenset({
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
})
_SENIORITY = SeniorityFact(36, date(_YEAR, 1, 1), SenioritySource.PAYSLIP)
#: First day of the base salary of every level in the bundle file of the
#: CCNLs whose 2026 pay tables start after January: the first tranche the
#: bundle holds, with no earlier table.  The dates are those of the sources
#: cited by each file, not checked here against a signed text:
#: - universita-tecnologi-aran: the tabellare of the tecnologi in force
#:   from 25 February 2026.
_LATE_TABLES = {
    "universita-tecnologi-aran": date(_YEAR, 2, 25),
}


def _employment(ccnl: CCNL, level_code: str) -> Employment:
    domestic = ccnl.meta.ccnl_id in _DOMESTIC
    return Employment(
        ccnl_id=ccnl.meta.ccnl_id,
        level_code=level_code,
        weekly_hours=WeeklyHours(Decimal(25)) if domestic else None,
        seniority=(
            SeniorityFact(
                36,
                date(_YEAR, 1, 1),
                SenioritySource.PAYSLIP,
                earned=EarnedIncrements(1, Decimal("18.78")),
            )
            if ccnl.meta.ccnl_id == "logistica-trasporto-confetra"
            and level_code == "6J"
            else _SENIORITY
        ),
        category=pricing_category(ccnl.parameters.seniority_increments, level_code),
        contract_type=Permanent(),
        employment_period=(
            # An entry level counted in effective service needs the hire.
            EmploymentPeriod(date(_YEAR, 1, 1))
            if ccnl.level_by_code(level_code).transition_service_months
            else None
        ),
    )


def _facts(ccnl: CCNL) -> PeriodFacts:
    if ccnl.meta.ccnl_id in _DOMESTIC:
        return PeriodFacts(contributable_hours=ContributableHours(Decimal(108)))
    return PeriodFacts()


def _runs(ccnl: CCNL) -> Iterator[tuple[str, int]]:
    """Yield ``(level, month)``: every month, every level at least once.

    Yields:
        Rotate levels across the months, then cover any missed level and the
        levels past the twelfth, moving their runs earlier if a level expires.
    """
    months_by_code = {
        level.code: [
            month
            for month in range(1, 13)
            if level.valid_until is None or date(_YEAR, month, 1) < level.valid_until
        ]
        for level in ccnl.levels
    }
    covered: set[str] = set()
    for month in range(1, 13):
        valid_codes = [
            code for code, months in months_by_code.items() if month in months
        ]
        code = valid_codes[(month - 1) % len(valid_codes)]
        covered.add(code)
        yield code, month
    for index, (code, months) in enumerate(months_by_code.items()):
        if months and (index >= 12 or code not in covered):
            month = index % 12 + 1
            yield code, month if month in months else months[0]


def _subsector(ccnl: CCNL, level_code: str) -> str | None:
    """Return the sub-sector a run of the level states.

    Returns:
        The first sub-sector the level exists only for, ``None`` for all.
    """
    subsectors = ccnl.level_by_code(level_code).subsectors
    return subsectors[0] if subsectors else None


def _outcome(ccnl: CCNL, level_code: str, month: int) -> MissingRuleError | None:
    """Return the missing rule of the run, ``None`` when it computed.

    Returns:
        The error of a run that misses a rule of the bundle.
    """
    request = PeriodInput(
        run=PayrollRun.regular(year=_YEAR, month=month),
        payment_date=date(_YEAR, month, 27),
        employment=_employment(ccnl, level_code),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector=_subsector(ccnl, level_code)
        ),
        facts=_facts(ccnl),
    )
    try:
        _ENGINE.calculate_period(request)
    except MissingRuleError as error:
        return error
    return None


def _window(summary: ContractSummary) -> ValidityWindow:
    assert summary.validity is not None, summary.ccnl_id
    return summary.validity


@pytest.mark.parametrize("ccnl_id", sorted(_CONTRACTS))
def test_the_window_predicts_every_run_of_the_year(ccnl_id: str) -> None:
    """Inside the window a run computes; outside it may miss a rule."""
    window = _window(_CONTRACTS[ccnl_id])
    ccnl = load_ccnl(ccnl_id)
    wrong: list[str] = []
    for level_code, month in _runs(ccnl):
        competence = date(_YEAR, month, 1)
        error = _outcome(ccnl, level_code, month)
        if error is None:
            continue
        if window.covers(competence) or window.covers(error.as_of):
            wrong.append(f"{level_code}/{month}: {error}")
    assert wrong == []


def test_only_the_contracts_with_a_late_window_miss_a_rule_in_2026() -> None:
    """A window from 1 January 2026 or earlier covers every run of 2026."""
    late = {
        c for c, s in _CONTRACTS.items() if _window(s).first_day > date(_YEAR, 1, 1)
    }
    assert set(_LATE_TABLES) <= late
    for ccnl_id, first_day in _LATE_TABLES.items():
        assert _window(_CONTRACTS[ccnl_id]).first_day == first_day


@pytest.mark.parametrize(("ccnl_id", "first_day"), sorted(_LATE_TABLES.items()))
def test_a_competence_year_leaves_out_the_months_before_the_tables(
    ccnl_id: str, first_day: date
) -> None:
    """The months the window does not cover are listed, the others computed."""
    ccnl = load_ccnl(ccnl_id)
    plan = CompetenceYearPlan(
        year=_YEAR,
        employment=_employment(ccnl, ccnl.levels[0].code),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
    result = _ENGINE.calculate_competence_year(plan)

    left_out = [u.payment.competence for u in result.uncovered_runs]
    expected = [
        date(_YEAR, m, 1) for m in range(1, 13) if date(_YEAR, m, 1) < first_day
    ]
    assert left_out == expected
    assert not any(_window(_CONTRACTS[ccnl_id]).covers(d) for d in left_out)
    assert all(r.period_id.month > len(expected) for r in result.period_results)
    assert not result.is_payable
    assert sum(b.code == "run_not_computed" for b in result.blockers) == len(left_out)
