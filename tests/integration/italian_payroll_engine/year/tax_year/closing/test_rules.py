"""Tests for the year change: close_tax_year and carried recoveries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.balance.cash.account.models import EarningsYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.transition.validators import (
    check_carried_recovery_advance,
)
from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year
from tests.integration.italian_payroll_engine.surtax.residence.builders import resident
from tests.knowledge.italian_payroll_engine.balance.builders import (
    fresh_tax_year,
)
from tests.unit.italian_payroll_engine.builders import year_plan

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"


def _recovery(tax_year: int, posted: int) -> RecoveryObligation:
    return RecoveryObligation(
        tax_year=tax_year,
        plan=RecoveryPlan(
            kind="trattamento_integrativo",
            original_amount=Decimal(160),
            installment_amount=Decimal(20),
            installments_total=8,
            installments_posted=posted,
        ),
    )


def _carrying(*recoveries: RecoveryObligation) -> EmploymentObligations:
    return EmploymentObligations(recoveries=recoveries)


class TestCloseTaxYear:
    """close_tax_year opens N+1 from a year-end state of N."""

    def test_resets_the_tax_year_and_carries_the_obligations(self) -> None:
        """Every YTD account restarts; the recovery keeps its origin year."""
        obligations = _carrying(_recovery(2026, 4))
        december = PayrollRunId.parse("2026-12-regular")
        accrual = EmploymentAccrualState(competence_runs=(december,))
        closing = PeriodState(
            accrual=accrual,
            cash=TaxCashState(
                tax_year=2026,
                payments=(PaymentId(december, date(2026, 12, 27)),),
                conguaglio=PaymentId(december, date(2026, 12, 27)),
                trattamento=TrattamentoAccount(
                    recognized=Decimal(160), recovered=Decimal(80)
                ),
                obligations=obligations,
            ),
        )

        opening = close_tax_year(closing)

        assert opening == PeriodState(
            accrual=accrual,
            cash=TaxCashState(tax_year=2027, obligations=obligations),
        )

    def test_the_known_sickness_crosses_the_tax_year(self) -> None:
        """An import's first known sick day stays known in the next year.

        A CCNL counting three years of sickness reads it in 2027 too: left
        behind, the history would read as complete.
        """
        december = PayrollRunId.parse("2026-12-regular")
        accrual = EmploymentAccrualState(
            competence_runs=(december,), sickness_known_from=date(2026, 1, 1)
        )
        payment = PaymentId(december, date(2026, 12, 27))
        closing = PeriodState(
            accrual=accrual,
            cash=TaxCashState(tax_year=2026, payments=(payment,), conguaglio=payment),
        )

        opening = close_tax_year(closing)

        assert opening.accrual.sickness_known_from == date(2026, 1, 1)

    def test_rejects_a_state_bound_to_no_tax_year(self) -> None:
        """A hand-built state without a run is not a year-end state."""
        with pytest.raises(InvalidInputError, match="bound to no tax year"):
            close_tax_year(PeriodState.zero())

    def test_rejects_a_state_without_a_run(self) -> None:
        """A state that never ran has no withholding schedule to complete."""
        with pytest.raises(InvalidInputError, match=r"payment \(none\) did not settle"):
            close_tax_year(PeriodState(cash=TaxCashState(tax_year=2026)))

    def test_closes_the_state_of_the_last_run_of_calculate_year(self) -> None:
        """The last run of a year calculation closes every withholding slot.

        With the residence the conguaglio determines the surtax, so the
        state it closes is chainable and carries its obligations to 2027.
        """
        year = calculate_competence_year(
            year_plan(
                2026,
                _CCNL,
                _LEVEL,
                facts=resident(),
                opening_state=fresh_tax_year(2026),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        closing = year.period_results[-1].closing_state

        opening = close_tax_year(closing)

        assert opening == PeriodState(
            accrual=year.closing_state.accrual,
            cash=TaxCashState(tax_year=2027, obligations=closing.cash.obligations),
        )
        assert opening.accrual.regular_months(2026) == 12

    def test_a_year_without_its_history_opens_one_without_it(self) -> None:
        """A year opened from zero for an untracked employment taints the next."""
        year = calculate_competence_year(
            year_plan(2026, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        opening = close_tax_year(year.period_results[-1].closing_state)

        assert not year.closing_state.history_known
        assert not opening.history_known

    def test_the_runs_left_out_cross_the_tax_year(self) -> None:
        """The uncomputed runs of the closing state open the next year."""
        year = calculate_competence_year(
            year_plan(2026, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        closing = year.period_results[-1].closing_state
        left_out = (PayrollRunId.parse("2025-12-thirteenth"),)

        opening = close_tax_year(replace(closing, uncomputed_runs=left_out))

        assert opening.uncomputed_runs == left_out
        assert close_tax_year(closing).uncomputed_runs == ()


class TestCarriedRecoveryInAYear:
    """A recovery opened in 2025 keeps running on the 2026 runs."""

    def test_remaining_installments_are_deducted_once(self) -> None:
        """Differential oracle: 3 installments left cost exactly 60.00.

        The 2025 plan has 5 of 8 installments posted.  January, February and
        March 2026 post the last three; the 2026 YTD accounts match a year
        without the plan.
        """
        opening = PeriodState(
            cash=TaxCashState(obligations=_carrying(_recovery(2025, 5)))
        )

        with_plan = calculate_competence_year(
            year_plan(2026, _CCNL, _LEVEL, opening_state=opening),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        without_plan = calculate_competence_year(
            year_plan(2026, _CCNL, _LEVEL),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        assert without_plan.annual_net - with_plan.annual_net == Decimal("60.00")
        posted = [
            r.closing_state.cash.obligations.recoveries
            for r in with_plan.period_results[:3]
        ]
        assert posted == [
            (_recovery(2025, 6),),
            (_recovery(2025, 7),),
            (),
        ]
        reasons = [
            d.reason_code
            for d in with_plan.decisions
            if d.capability == "trattamento_integrativo_recovery"
        ]
        assert reasons == [
            "installment_posted",
            "installment_posted",
            "last_installment_posted",
        ]
        last_with = with_plan.period_results[-1].closing_state.cash
        last_without = without_plan.period_results[-1].closing_state.cash
        assert last_with == last_without

    def test_rejects_an_opening_state_with_unidentified_totals(self) -> None:
        """Totals without their payments cannot tell which runs are paid."""
        opening = PeriodState(
            cash=TaxCashState(
                tax_year=2026, earnings=EarningsYtd(gross=Decimal("1000.00"))
            )
        )

        with pytest.raises(InvalidInputError, match="identify every payment"):
            calculate_competence_year(
                year_plan(2026, _CCNL, _LEVEL, opening_state=opening),
                repo=bundled_repository(),
                resolver=bundled_policies(),
            )

    def test_rejects_a_run_before_the_origin_of_a_recovery(self) -> None:
        """A 2027 recovery cannot be applied to a 2026 run."""
        with pytest.raises(InvalidInputError, match="after the tax year of the run"):
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=1),
                payment_date=date(2026, 1, 28),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                opening_state=PeriodState(
                    cash=TaxCashState(obligations=_carrying(_recovery(2027, 0)))
                ),
            )


class TestYearRequestOpeningState:
    """CompetenceYearPlan.opening_state reaches the year calculation."""

    def test_carried_recovery_through_the_facade(self) -> None:
        """The engine applies the 2025 recovery to the 2026 year it computes."""
        engine = PayrollEngine.bundled()
        request = year_plan(2026, _CCNL, _LEVEL)
        opening = PeriodState(
            cash=TaxCashState(obligations=_carrying(_recovery(2025, 5)))
        )

        with_plan = engine.calculate_competence_year(
            replace(request, opening_state=opening)
        )
        without_plan = engine.calculate_competence_year(request)

        first = with_plan.period_results[0].closing_state.cash.obligations
        assert first == _carrying(_recovery(2025, 6))
        assert without_plan.annual_net - with_plan.annual_net == Decimal("60.00")


class TestCurrentYearRecovery:
    """A recovery of the current tax year still runs through the conguaglio."""

    def test_last_installment_in_december_carries_nothing(self) -> None:
        """A plan that ends in December leaves no obligation for 2027."""
        opening = PeriodState(
            cash=TaxCashState(
                tax_year=2026,
                trattamento=TrattamentoAccount(
                    recognized=Decimal(160), recovered=Decimal(140)
                ),
                obligations=_carrying(_recovery(2026, 7)),
            )
        )

        result = calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(50)),
                period_id=PeriodId(year=2026, month=12),
                payment_date=date(2026, 12, 28),
                ccnl_id=_CCNL,
                level_code=_LEVEL,
                opening_state=opening,
                planned_payments=(),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        assert result.closing_state.cash.obligations == EmploymentObligations()
        assert result.closing_state.cash.trattamento.recovered == Decimal(160)
        assert close_tax_year(result.closing_state).cash.obligations.recoveries == ()


class TestCarriedRecoveryInvariant:
    """carried_recovery_advance checks the installment and the plan advance."""

    def test_reports_a_missing_installment_and_a_plan_not_advanced(self) -> None:
        """Dropping the posting and the advance yields two violations."""
        opening = PeriodState(
            cash=TaxCashState(obligations=_carrying(_recovery(2025, 5)))
        )
        result = calculate_competence_year(
            year_plan(2026, _CCNL, _LEVEL, opening_state=opening),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        ).period_results[0]
        tampered = replace(
            result,
            ledger_entries=tuple(
                e for e in result.ledger_entries if "_recovery_" not in e.entry_id
            ),
            closing_state=replace(
                result.closing_state,
                cash=replace(
                    result.closing_state.cash, obligations=opening.cash.obligations
                ),
            ),
        )

        assert check_carried_recovery_advance(result, opening) == []
        violations = check_carried_recovery_advance(tampered, opening)
        assert [v.invariant_id for v in violations] == ["carried_recovery_advance"] * 2
        assert violations[0].expected == Decimal(20)
        assert violations[0].actual is None
