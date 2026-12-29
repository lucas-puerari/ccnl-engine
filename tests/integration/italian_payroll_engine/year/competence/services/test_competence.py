"""Unit tests for calculate_competence_year() and WorkCalendar."""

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
    PeriodFacts,
)
from italian_payroll_engine.assurance.models import BlockerCode
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import (
    FamilyComposition,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from italian_payroll_engine.year.payment.sequence import services as sequence_module
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    DegradedRepository,
    without_daily_quota,
)
from tests.integration.italian_payroll_engine.surtax.residence.builders import resident
from tests.knowledge.italian_payroll_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026


class TestYearResult:
    """CompetenceYearResult stores period results and aggregated totals."""

    def test_frozen(self) -> None:
        """CompetenceYearResult is immutable."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        with pytest.raises(AttributeError):
            result.year = 2025  # type: ignore[misc]

    def test_year_stored(self) -> None:
        """Year matches the requested year."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert result.year == _YEAR

    def test_calendar_year_mismatch_raises(self) -> None:
        """An override for another year raises InvalidInputError."""
        override = CalendarOverride(
            calendar=WorkCalendar.from_additional_months(2025, 13),
            reason=CalendarOverrideReason.PAYMENT_MONTH,
            note="wrong year",
        )
        with pytest.raises(InvalidInputError, match="year 2025"):
            calculate_competence_year(
                year_plan(_YEAR, _CCNL, _LEVEL, calendar_override=override),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )


class TestCalculateYear:
    """calculate_competence_year() chains calculate_period across every run."""

    def test_produces_13_period_results(self) -> None:
        """Metalmeccanico grants a tredicesima: 12 regular runs plus one."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert len(result.period_results) == 13

    def test_annual_gross_equals_sum_of_periods(self) -> None:
        """annual_gross is the exact sum of all period_gross values."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        expected = sum((r.period_gross for r in result.period_results), Decimal(0))
        assert result.annual_gross == expected

    def test_annual_net_equals_sum_of_periods(self) -> None:
        """annual_net is the exact sum of all period_net values."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        expected = sum((r.period_net for r in result.period_results), Decimal(0))
        assert result.annual_net == expected

    def test_annual_employer_cost_equals_sum_of_periods(self) -> None:
        """annual_employer_cost is the exact sum of all period_employer_cost values."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        expected = sum(
            (r.period_employer_cost for r in result.period_results), Decimal(0)
        )
        assert result.annual_employer_cost == expected

    def test_state_threaded_across_periods(self) -> None:
        """Closing state of period N is the opening state of period N+1."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        for i in range(1, 12):
            prev = result.period_results[i - 1]
            curr = result.period_results[i]
            assert curr.closing_state.accrual.regular_months(_YEAR) == (
                prev.closing_state.accrual.regular_months(_YEAR) + 1
            )

    def test_regular_months_reach_12(self) -> None:
        """After the year twelve regular months are closed, extra runs aside."""
        closing = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        ).closing_state
        assert closing.accrual.regular_months(_YEAR) == 12

    def test_period_ids_are_in_order(self) -> None:
        """Regular period results are ordered January to December."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        regular = [
            r
            for r in result.period_results
            if r.run is not None and r.run.run_kind == "regular"
        ]
        for i, pr in enumerate(regular, start=1):
            assert pr.period_id.month == i
            assert pr.period_id.year == _YEAR

    def test_explicit_contract_type(self) -> None:
        """An explicitly supplied contract_type is used instead of the default."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, contract_type=Permanent()),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert len(result.period_results) == 13

    def test_month_keyed_events_injected(self) -> None:
        """Events keyed by month are applied to the correct period."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 3, 10),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={3: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        # March net must be lower than January net (absence in EMPLOYEE_DEDUCTIONS)
        jan_net = result.period_results[0].period_net
        mar_net = result.period_results[2].period_net
        assert mar_net < jan_net

    def test_all_period_gross_values_positive(self) -> None:
        """With no events every period_gross value is positive."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        for r in result.period_results:
            assert r.period_gross > Decimal(0)

    def test_gross_ytd_accumulates_correctly(self) -> None:
        """gross_ytd in the last closing state equals annual_gross."""
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        dec_state = result.period_results[-1].closing_state
        assert dec_state.cash.earnings.gross == result.annual_gross

    def test_calendar_none_auto_derives_from_ccnl(self) -> None:
        """Without an override the CCNL additional_months sets the calendar.

        metalmeccanico-federmeccanica has additional_months=13: one
        tredicesima paid in December.
        """
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert result.calendar == WorkCalendar.from_additional_months(_YEAR, 13)
        assert result.calendar_override is None


class TestEmploymentPeriodRuns:
    """The employment period selects the runs of the year."""

    def test_mid_month_hire_starts_in_the_hire_month(self) -> None:
        """Hired 15 March, open-ended: March to December plus the tredicesima."""
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                _CCNL,
                _LEVEL,
                employment_period=EmploymentPeriod(date(_YEAR, 3, 15)),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        runs = [
            (r.period_id.month, r.run.run_kind) for r in result.period_results if r.run
        ]
        assert runs == [(m, RunKind.REGULAR) for m in range(3, 13)] + [
            (12, RunKind.THIRTEENTH)
        ]

    def test_partial_month_is_prorated_and_whole_months_are_not(self) -> None:
        """Hired 15 March: March pays 14/26 of 2,158.26, April the month.

        By hand: 1 March 2026 is a Sunday; 16-21, 23-28, 30 and 31 March
        are the 14 Mondays to Saturdays employed (15 March is a Sunday), so
        March pays 2,158.26 x 14 / 26 = 1,162.14.
        """
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                _CCNL,
                _LEVEL,
                facts=resident(),
                employment_period=EmploymentPeriod(date(_YEAR, 3, 15)),
                current_year=employment_only(_YEAR),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        march, april = result.period_results[0], result.period_results[1]
        assert march.period_gross == Decimal("1162.14")
        assert april.period_gross == Decimal("2158.26")
        assert [i.code for i in march.issues] == []
        assert march.assurance.calculation is CalculationStatus.FINAL

    def test_year_assurance_combines_the_runs(self) -> None:
        """A CCNL without a partial-month rule blocks March and the year once.

        Without a daily divisor the hire month is not paid as a full
        month, its blocker reaches the year exactly once.
        """
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                DEGRADED,
                "3",
                employment_period=EmploymentPeriod(date(_YEAR, 3, 15)),
            ),
            repo=DegradedRepository(without_daily_quota),
            resolver=bundled_policies(),
        )
        march = result.period_results[0]
        partial = (
            BlockerCode.MISSING_RULE,
            "base_salary",
            "partial_month_rule_missing",
        )
        keys = [(b.code, b.feature, b.detail) for b in result.blockers]

        assert march.period_gross == Decimal("0.00")
        assert partial in {(b.code, b.feature, b.detail) for b in march.blockers}
        assert keys.count(partial) == 1
        assert len(keys) == len(set(keys))
        assert not result.is_payable
        assert set(result.rulesets) == {
            ruleset for run in result.period_results for ruleset in run.rulesets
        }

    def test_termination_in_may_has_no_december_tredicesima(self) -> None:
        """Resigned 31 May: five regular runs, no extra-month run.

        The income of five months is within the 20,000 EUR limit of the
        somma esente, whose reddito complessivo (L. 207/2024 art. 1 c. 4)
        includes the income beyond this employment the plan does not state,
        and the leave left at the termination of an employment begun in 2020
        is not known from the fresh opening balances: the result is
        incomplete for those two.
        """
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                _CCNL,
                _LEVEL,
                facts=resident(),
                employment_period=EmploymentPeriod(
                    date(2020, 1, 1),
                    date(_YEAR, 5, 31),
                    ended_by=TerminationCause.RESIGNATION,
                    just_cause=False,
                    naspi_case=NaspiCase.ORDINARY,
                ),
                opening_state=fresh_tax_year(_YEAR),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert [r.run.run_kind for r in result.period_results if r.run] == [
            RunKind.REGULAR
        ] * 5
        assert result.assurance.calculation is CalculationStatus.INCOMPLETE
        assert {i.code for r in result.period_results for i in r.issues} == {
            "somma_esente_income_unknown",
            "leave_history_unknown",
        }

    def test_employment_outside_the_year_is_rejected(self) -> None:
        """An employment ended in 2025 has nothing to compute in 2026."""
        with pytest.raises(InvalidInputError, match="no day in 2026"):
            calculate_competence_year(
                year_plan(
                    _YEAR,
                    _CCNL,
                    _LEVEL,
                    employment_period=EmploymentPeriod(
                        date(2025, 1, 1), date(2025, 12, 31)
                    ),
                ),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )

    def test_requests_carry_selected_slots_and_clipped_window(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Slots match the selected runs; the windows start at hire.

        Hired 10 March: March has 22 employed days, so it qualifies.  The
        quattordicesima accrues March to June (4/12), the tredicesima March
        to December (10/12).
        """
        requests: list[PeriodCalculationRequest] = []

        def _spy(req: PeriodCalculationRequest, **kwargs: object) -> PeriodResult:
            requests.append(req)
            return calculate_period(req, **kwargs)  # type: ignore[arg-type]

        monkeypatch.setattr(sequence_module, "calculate_period", _spy)
        calculate_competence_year(
            year_plan(
                _YEAR,
                "commercio-confcommercio",
                "4",
                employment_period=EmploymentPeriod(date(_YEAR, 3, 10)),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        schedule = requests[0].withholding_schedule
        assert schedule is not None
        assert tuple(s.run for s in schedule.slots) == tuple(
            r.run for r in requests if r.run is not None
        )
        accruals = {
            r.run.run_kind: r.extra_month_accrual
            for r in requests
            if r.run is not None and r.extra_month_accrual is not None
        }
        fourteenth = accruals[RunKind.FOURTEENTH]
        thirteenth = accruals[RunKind.THIRTEENTH]
        assert fourteenth.window.start == date(_YEAR, 3, 10)
        assert fourteenth.window.nominal_start == date(_YEAR - 1, 7, 1)
        assert fourteenth.months == 4
        assert thirteenth.window.start == date(_YEAR, 3, 10)
        assert thirteenth.months == 10
        assert requests[0].extra_month_accrual is None
        assert all(not r.extra_month_settlements for r in requests)


class TestCalendarOverride:
    """An override replaces the standard calendar only when it is valid."""

    def test_payment_month_override_keeps_the_annual_gross(self) -> None:
        """Alimentari PMI quattordicesima paid in July: same gross, later run."""
        ccnl_id = "alimentari-pmi-unionalimentari"
        override = CalendarOverride(
            calendar=WorkCalendar.from_additional_months(
                _YEAR, 14, fourteenth_payment_month=7
            ),
            reason=CalendarOverrideReason.PAYMENT_MONTH,
            note="quattordicesima paid with the July salary",
        )
        standard = calculate_competence_year(
            year_plan(_YEAR, ccnl_id, "4"),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        moved = calculate_competence_year(
            year_plan(_YEAR, ccnl_id, "4", calendar_override=override),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        run_ids = [r.run.run_id for r in moved.period_results if r.run is not None]
        assert run_ids[7] == f"{_YEAR}-07-fourteenth"
        assert moved.annual_gross == standard.annual_gross
        assert moved.calendar is override.calendar
        assert moved.calendar_override is override

    def test_withholding_schedule_follows_the_override(self) -> None:
        """Every run carries a slot of the same schedule built from the override."""
        override = CalendarOverride(
            calendar=WorkCalendar.from_additional_months(_YEAR, 14),
            reason=CalendarOverrideReason.MORE_FAVOURABLE_TREATMENT,
            note="company agreement grants a quattordicesima",
        )
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, calendar_override=override),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert len(result.period_results) == 14
        last = result.period_results[-1].closing_state
        assert last.cash.withholding_payments_closed == 14

    def test_override_that_drops_the_ccnl_extra_month_is_rejected(self) -> None:
        """No reason lets an override remove the tredicesima the CCNL grants."""
        override = CalendarOverride(
            calendar=WorkCalendar(year=_YEAR),
            reason=CalendarOverrideReason.PAYMENT_MONTH,
            note="no tredicesima",
        )
        with pytest.raises(InvalidInputError, match="thirteenth"):
            calculate_competence_year(
                year_plan(_YEAR, _CCNL, _LEVEL, calendar_override=override),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )


def test_a_december_paid_in_the_next_tax_year_after_the_end_computes() -> None:
    """A December paid on 20 January 2027 for an employment ended in 2026.

    The run opens tax year 2027, in which the employment has no day: the
    somma esente cannot annualise its income and grants nothing, instead
    of dividing by zero.
    """
    hired = date(2026, 1, 1)
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, date(2026, 12, 31)),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            payment_dates={12: date(2027, 1, 20)},
            default_facts=PeriodFacts(family_composition=FamilyComposition()),
        )
    )

    (december,) = [
        r for r in year.period_results if r.run and r.run.run_id == "2026-12-regular"
    ]
    assert december.payment_date == date(2027, 1, 20)
    somma = [d for d in december.decisions if d.capability == "somma_esente"]
    assert all(d.amount == 0 for d in somma)
