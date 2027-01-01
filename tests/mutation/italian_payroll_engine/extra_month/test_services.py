"""Extra-month ratei in the year: run rateo, settlement at termination, absences."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import _standalone_accrual
from italian_payroll_engine.irpef.computation.services import compute_tax
from italian_payroll_engine.irpef.deduction.rules import work_income_deduction
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.integration.italian_payroll_engine.withholding.builders import (
    calendar_schedule,
)
from tests.unit.italian_payroll_engine.builders import (
    WORK_DEDUCTION_2026,
    make_year_rules,
    year_plan,
)
from tests.unit.italian_payroll_engine.irpef.builders import (
    ANNUAL_TAX_FACTS,
    OPENING_TAX_CREDITS,
    ORDINARY_TAX_RUN,
    tax_withholding,
)

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import CompetenceYearResult

_COMMERCIO = "commercio-confcommercio"
_METALMECCANICO = "metalmeccanico-federmeccanica"
_YEAR = 2026


def _commercio_year(employment: EmploymentPeriod) -> CompetenceYearResult:
    return calculate_competence_year(
        year_plan(_YEAR, _COMMERCIO, "4", employment_period=employment),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _extra_items(result: CompetenceYearResult) -> dict[str, Decimal]:
    return {
        item.item_id: item.amount
        for r in result.period_results
        for item in r.pay_items
        if item.kind == "extra_month_earning"
    }


class TestTerminationSettlement:
    """Ratei of extra months not yet paid are liquidated on the last run."""

    def test_both_extra_months_settle_on_the_termination_run(self) -> None:
        """July to September: 3/12 of each, 445.95 on a 1,783.75 monthly pay."""
        result = _commercio_year(
            EmploymentPeriod(date(_YEAR, 7, 1), date(_YEAR, 9, 30))
        )
        september = result.period_results[-1]
        assert _extra_items(result) == {
            "extra_month_thirteenth_2026-09-regular": Decimal("445.95"),
            "extra_month_fourteenth_2026-09-regular": Decimal("445.95"),
        }
        policies = {
            e.policy_decision_id
            for e in september.ledger_entries
            if e.pay_item_kind == "extra_month_earning"
        }
        assert policies == {"it/earning/extra_month"}
        # The residual leave of the three months is paid too (Art. 159):
        # 6.5 days at 1,783.75 / 26 = 445.94 and 8 hours at / 168 = 84.94.
        leave = Decimal("445.94") + Decimal("84.94")
        assert september.period_gross == Decimal("2675.65") + leave
        # 1,784 + 1,784 + 3,207: each month to the whole euro (INPS circ. 208/2001).
        assert september.closing_state.accrual.inps_base(_YEAR).own == Decimal(
            "6775.00"
        )

    def test_fourteenth_due_after_termination_settles_on_final_run(self) -> None:
        """Ended 10 June: May closes both extras on the June regular run.

        Ten June days do not qualify: the fourteenth accrues July 2025
        to May 2026 (11/12), the thirteenth January to May (5/12).
        """
        employment = EmploymentPeriod(date(2020, 1, 1), date(_YEAR, 6, 10))
        result = _commercio_year(employment)
        kinds = [r.run.run_kind for r in result.period_results if r.run]
        assert kinds[-1] == RunKind.REGULAR
        assert RunKind.FOURTEENTH not in kinds
        assert _extra_items(result) == {
            "extra_month_thirteenth_2026-06-regular": Decimal("743.23"),
            "extra_month_fourteenth_2026-06-regular": Decimal("1635.11"),
        }

    def test_short_employment_below_the_threshold_settles_nothing(self) -> None:
        """Employed 20 to 30 September: 11 days, no qualifying month.

        The September run pays its daily quotas: 20 September 2026 is a
        Sunday, 21-26 and 28-30 are 9 Mondays to Saturdays, so
        1,783.75 x 9 / 26 = 617.45.
        """
        result = _commercio_year(
            EmploymentPeriod(date(_YEAR, 9, 20), date(_YEAR, 9, 30))
        )
        assert _extra_items(result) == {}
        assert result.annual_gross == Decimal("617.45")

    def test_thirteen_month_contract_settles_only_the_tredicesima(self) -> None:
        """Metalmeccanico ended 31 May: the May run pays 5/12 of the 13th."""
        result = calculate_competence_year(
            year_plan(
                _YEAR,
                _METALMECCANICO,
                "C3",
                employment_period=EmploymentPeriod(
                    date(2020, 1, 1), date(_YEAR, 5, 31)
                ),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert list(_extra_items(result)) == ["extra_month_thirteenth_2026-05-regular"]


class TestSuspendingAbsences:
    """Only absences flagged as suspending accrual reduce the ratei."""

    def test_aspettativa_removes_a_month_from_the_tredicesima(self) -> None:
        """Twenty days of aspettativa in April leave ten: April drops out."""
        absence = AbsenceEvent(
            event_date=date(_YEAR, 4, 1),
            hours=Decimal(120),
            hourly_rate=Decimal(10),
            end_date=date(_YEAR, 4, 20),
            suspends_accrual=True,
        )
        full = calculate_competence_year(
            year_plan(_YEAR, _METALMECCANICO, "C3"),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        reduced = calculate_competence_year(
            year_plan(_YEAR, _METALMECCANICO, "C3", events={4: (absence,)}),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert reduced.period_results[-1].period_gross < (
            full.period_results[-1].period_gross
        )


class TestStandaloneExtraRun:
    """A period request without an accrual counts it from the employment."""

    @staticmethod
    def _gross(
        ccnl: str, level: str, run: PayrollRun, employment: EmploymentPeriod | None
    ) -> Decimal:
        calendar = WorkCalendar.from_additional_months(_YEAR, 14)
        request = PeriodCalculationRequest(
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(50)
            ),
            period_id=PeriodId(year=_YEAR, month=run.month),
            payment_date=date(_YEAR, run.month, 28),
            ccnl_id=ccnl,
            level_code=level,
            run=run,
            employment_period=employment,
            withholding_schedule=calendar_schedule(calendar),
        )
        return calculate_period(
            request, repo=bundled_repository(), resolver=bundled_policies()
        ).period_gross

    @pytest.mark.census("cooperative-sociali")
    def test_half_quattordicesima_takes_the_ccnl_fraction(self) -> None:
        """Cooperative Sociali grants 13.5 months: the 14th is half a month."""
        run = PayrollRun.fourteenth(_YEAR, 6)
        full = self._gross(
            "cooperative-sociali", "D2", PayrollRun.regular(_YEAR, 6), None
        )
        half = self._gross("cooperative-sociali", "D2", run, None)
        assert half == pytest.approx(full / 2, abs=Decimal("0.02"))

    def test_an_extra_month_absent_from_the_ccnl_is_rejected(self) -> None:
        """Federmeccanica grants 13 months: no quattordicesima, the 13th stays."""
        hired = EmploymentPeriod(date(_YEAR, 1, 1))
        with pytest.raises(InvalidInputError, match="grants no fourteenth"):
            self._gross(_METALMECCANICO, "C3", PayrollRun.fourteenth(_YEAR, 6), hired)
        thirteenth = self._gross(
            _METALMECCANICO, "C3", PayrollRun.thirteenth(_YEAR, 12), hired
        )
        assert thirteenth > 0


def test_employment_days_reach_the_work_deduction() -> None:
    """Employed 1 July to 30 September: 92 days reach the art. 13 deduction."""
    result = _commercio_year(EmploymentPeriod(date(_YEAR, 7, 1), date(_YEAR, 9, 30)))
    last = result.period_results[-1]
    components = {c.name: c.amount for c in last.tax_computation.components}
    taxable = last.closing_state.cash.earnings.taxable
    assert components["work_deduction"] == work_income_deduction(
        taxable, 92, constants=WORK_DEDUCTION_2026
    )
    assert components["work_deduction"] < work_income_deduction(
        taxable, constants=WORK_DEDUCTION_2026
    )


def test_employment_days_are_capped_at_365() -> None:
    """A leap year fully employed has 366 days; the deduction uses 365."""
    rules = make_year_rules()
    capped = compute_tax(
        Decimal(20_000),
        rules,
        facts=replace(ANNUAL_TAX_FACTS, eligible_work_days=366),
        withholding=tax_withholding(12),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    ).computation
    full = compute_tax(
        Decimal(20_000),
        rules,
        facts=ANNUAL_TAX_FACTS,
        withholding=tax_withholding(12),
        credit_state=OPENING_TAX_CREDITS,
        run=ORDINARY_TAX_RUN,
    ).computation
    assert capped == full


@pytest.mark.parametrize(
    ("prior", "fraction"),
    [(None, "0.9722"), (Decimal("0.5"), "0.9306")],
    ids=["no_earlier_loss", "half_a_rateo_lost_before"],
)
def test_a_thirteenth_loses_the_days_paid_in_part(
    prior: Decimal | None, fraction: str
) -> None:
    """School art. 80 c. 6: June at half pay, 1 to 10 June already out.

    Twenty days of June at half are 20 x 0.5 / 30 = 1/3 of a rateo: 12 less
    1/3 over 12 is 0.9722, less half a rateo more 0.9306.  The first five days
    accrue no extra month, the next five no thirteenth.
    """
    june = tuple(date(2026, 6, day) for day in range(1, 11))
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        non_accruing_days=june[:5],
        kind_non_accruing_days=june[5:],
    )
    state = PeriodState.zero()
    accrued = replace(state.accrual, extra_month_windows=(window,))
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 27),
        ccnl_id="istruzione-ricerca-aran",
        level_code="ASSISTENTE",
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        opening_state=replace(state, accrual=accrued),
        thirteenth_reduced_ratei=prior,
        events=(
            AbsenceEvent(
                june[0],
                hours=Decimal(160),
                end_date=date(2026, 6, 30),
                reason="criminal_case_suspension",
                suspends_accrual=False,
            ),
        ),
    )

    accrual = _standalone_accrual(
        request,
        load_ccnl("istruzione-ricerca-aran"),
        date(2026, 12, 27),
        ExtraMonthKind.THIRTEENTH,
        PayrollRun.thirteenth(2026, 12),
    )

    assert accrual.fraction.quantize(Decimal("0.0001")) == Decimal(fraction)
