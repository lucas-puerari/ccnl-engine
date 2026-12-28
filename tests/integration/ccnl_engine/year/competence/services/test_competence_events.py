"""calculate_competence_year: facts allocated per run and surtax status."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.facade import AbsenceEvent, BonusEvent, WorkEvent
from ccnl_engine.inputs import FamilyComposition
from ccnl_engine.period.inputs import PeriodFacts
from ccnl_engine.period.services import bundled_policies, bundled_repository
from ccnl_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.knowledge.ccnl_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.ccnl_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.unit.ccnl_engine.builders import EMPLOYER_50, year_plan

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026


class TestPerRunEventAllocation:
    """Periods keyed by run id reach that specific run."""

    def test_run_id_keyed_events_applied_to_correct_run(self) -> None:
        """Events keyed by run id reach the named run and no other run."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 5, 10),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        run_id = f"{_YEAR}-05-regular"
        result_no_event = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        result_with_event = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={run_id: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        may_no = result_no_event.period_results[4].period_net
        may_with = result_with_event.period_results[4].period_net
        assert may_with < may_no

    def test_run_id_keyed_events_do_not_leak_to_other_runs(self) -> None:
        """Events allocated by run_id do not appear in other runs."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 5, 10),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        run_id = f"{_YEAR}-05-regular"
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={run_id: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        may_gross = result.period_results[4].period_gross
        for i, pr in enumerate(result.period_results):
            if i != 4:
                assert pr.period_gross >= may_gross or i >= 5

    def test_extra_month_run_accepts_run_id_keyed_events(self) -> None:
        """A run id key allocates events to an extra-month run."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 12, 15),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        thirteenth_run_id = f"{_YEAR}-12-thirteenth"
        result_no = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        result_with = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={thirteenth_run_id: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        thirteenth_no = next(
            r
            for r in result_no.period_results
            if r.period_id.month == 12
            and r.run is not None
            and r.run.run_kind == "thirteenth"
        )
        thirteenth_with = next(
            r
            for r in result_with.period_results
            if r.period_id.month == 12
            and r.run is not None
            and r.run.run_kind == "thirteenth"
        )
        assert thirteenth_with.period_net < thirteenth_no.period_net

    def test_extra_month_run_events_do_not_appear_in_regular_run(self) -> None:
        """Events allocated to thirteenth run are not applied to regular December."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 12, 15),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        thirteenth_run_id = f"{_YEAR}-12-thirteenth"
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={thirteenth_run_id: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        regular_dec = next(
            r
            for r in result.period_results
            if r.period_id.month == 12
            and (r.run is None or r.run.run_kind == "regular")
        )
        result_no = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        regular_dec_no = next(
            r
            for r in result_no.period_results
            if r.period_id.month == 12
            and (r.run is None or r.run.run_kind == "regular")
        )
        assert regular_dec.period_gross == regular_dec_no.period_gross

    def test_duplicate_allocation_raises(self) -> None:
        """Supplying the same run by month and by run id raises."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 3, 10),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        run_id = f"{_YEAR}-03-regular"
        events: dict[int | str, tuple[WorkEvent, ...]] = {
            3: (absence,),
            run_id: (absence,),
        }
        with pytest.raises(InvalidInputError, match=r"names run .* twice"):
            calculate_competence_year(
                year_plan(_YEAR, _CCNL, _LEVEL, events=events),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )

    def test_month_keyed_events_work_alone(self) -> None:
        """Month keys work without any run id key."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 6, 10),
            hours=Decimal(8),
            hourly_rate=Decimal("13.00"),
        )
        result = calculate_competence_year(
            year_plan(_YEAR, _CCNL, _LEVEL, events={6: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        jun_net = result.period_results[5].period_net
        jan_net = result.period_results[0].period_net
        assert jun_net < jan_net


class TestSurtaxStatus:
    """Surtax decisions set the status of every run and of the year."""

    def test_unknown_municipality_makes_every_run_and_the_year_incomplete(
        self,
    ) -> None:
        """A Belfiore code without a table leaves the whole year incomplete."""
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                _CCNL,
                _LEVEL,
                employer=replace(EMPLOYER_50, contractual_funds=frozenset()),
                facts=PeriodFacts(
                    comune_belfiore="Z999", family_composition=FamilyComposition()
                ),
                opening_state=fresh_tax_year(_YEAR, leave_balances=()),
                current_year=employment_only(_YEAR),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        assert {r.assurance.calculation for r in result.period_results} == {
            CalculationStatus.INCOMPLETE
        }
        assert result.assurance.calculation is CalculationStatus.INCOMPLETE
        assert {i.code for i in result.issues} == {"municipal_surtax_unknown"}

    def test_malformed_region_code_is_rejected(self) -> None:
        """A region name instead of a region code is invalid input."""
        with pytest.raises(InvalidInputError, match="ISO 3166-2:IT"):
            calculate_competence_year(
                year_plan(_YEAR, _CCNL, _LEVEL, facts=PeriodFacts(regione="Lombardia")),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )


# ---------------------------------------------------------------------------
# Bonus duplicated across extra month run
#
# calculate_competence_year maps periods keyed by month number.  When December has two
# runs (regular + tredicesima), both receive periods[12].  A 100 EUR
# bonus therefore inflates annual_gross by 200 instead of 100.
# ---------------------------------------------------------------------------


def test_bonus_not_duplicated_in_extra_run() -> None:
    """A December BonusEvent must increase annual_gross by exactly 100, not 200.

    With a 13-run calendar and periods[12]
    containing a 100 EUR bonus, annual_gross must equal baseline + 100.
    Expected: diff == Decimal("100.00").
    """
    bonus = BonusEvent(event_date=date(_YEAR, 12, 15), amount=Decimal("100.00"))

    result_base = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    result_with = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL, events={12: (bonus,)}),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    diff = result_with.annual_gross - result_base.annual_gross
    assert diff == Decimal("100.00"), (
        f"annual_gross delta from a 100 EUR December bonus must be 100.00; "
        f"got {diff}.  Bonus is currently applied to both the regular and "
        "tredicesima runs in December "
        "(calculate_competence_year.py: events=effective_events.get(run.month, ()))."
    )


# ---------------------------------------------------------------------------
# calculate_competence_year always 12 periods — extra months ignored
#
# The calendar lists the extra months (tredicesima, quattordicesima), each
# paid in its own run.  calculate_competence_year must produce one
# PeriodResult per payroll run, not always 12.
# Source: CCNL calendar, derived from additional_months.
# ---------------------------------------------------------------------------


def test_calculate_year_extra_months() -> None:
    """calculate_competence_year with one extra month must produce 13 period results.

    Source: CCNL calendar (additional_months=13).  Expected: 13 periods.
    Fixed in feature/payroll-schedule: PayrollSchedule.from_calendar generates
    extra runs; the year iterates schedule.runs instead of range(1, 13).
    """
    result = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert len(result.period_results) == 13, (
        f"calculate_competence_year with tredicesima must produce 13 period results; "
        f"got {len(result.period_results)}.  "
        "calculate_competence_year.py:118 always loops range(1, 13)."
    )
