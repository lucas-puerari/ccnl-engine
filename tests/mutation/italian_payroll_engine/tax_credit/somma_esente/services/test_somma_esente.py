"""Somma esente of a run: share, conguaglio and recovery (L. 207/2024 art. 1)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    SOMMA_ESENTE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.irpef.results import TaxComputation, TaxLineItem
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.tax_credit.account.models import SommaEsenteAccount
from italian_payroll_engine.tax_credit.models import SommaEsenteBand, SommaEsenteRules
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.somma_esente.services import (
    SommaEsenteOutcome,
    SommaEsentePosting,
    resolve_somma_esente,
)
from italian_payroll_engine.withholding.schedule.models import WithholdingPosition
from tests.integration.italian_payroll_engine.period.builders import (
    account_total,
    period_request,
)
from tests.unit.italian_payroll_engine.builders import make_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.sector.models import YearRules

_ZERO = Decimal(0)
_YEAR = 2026
# 12 slots, one per regular month.
_SLOTS = 12
_RULES = make_year_rules().model_copy(
    update={
        "somma_esente": SommaEsenteRules(
            bands=[SommaEsenteBand(up_to=Decimal(20000), rate=Decimal("0.07"))]
        )
    }
)
#: No income beyond this employment in 2026: the reddito complessivo of
#: L. 207/2024 art. 1 c. 4 is the employment income.
_EMPLOYMENT_ONLY = CurrentYearTaxFacts.employment_only(_YEAR, date(_YEAR, 1, 1))
_POSTING = SommaEsentePosting(
    resolver=load_policy_resolver(),
    policy_context=PolicyContext(year=_YEAR, as_of=date(_YEAR, 12, 1)),
    competence_period=CompetencePeriod(year=_YEAR, month=12),
    payment_date=date(_YEAR, 12, 28),
    run_id="2026-12-thirteenth",
)


def _tax(annual: Decimal | None, period: Decimal = Decimal(100)) -> TaxComputation:
    """Return a computation with the annual somma esente and its run share.

    ``period`` is the percentage applied to the income the run pays (AdE
    circ. 4/E/2025 par. 1.2).

    Returns:
        The computation, without somma esente when ``annual`` is ``None``.
    """
    components = (
        ()
        if annual is None
        else (
            TaxLineItem(
                name="somma_esente", amount=annual, rule_id="r", fonte="L. 207/2024"
            ),
            TaxLineItem(
                name="somma_esente_period", amount=period, rule_id="r", fonte="4/E"
            ),
        )
    )
    return TaxComputation(
        ordinary_tax=_ZERO,
        trattamento_integrativo=_ZERO,
        withholding_due=_ZERO,
        components=components,
    )


def _opening(
    *,
    recognized: Decimal = _ZERO,
    recovered: Decimal = _ZERO,
    plan: RecoveryPlan | None = None,
) -> PeriodState:
    obligations = (
        EmploymentObligations()
        if plan is None
        else EmploymentObligations(
            recoveries=(RecoveryObligation(tax_year=_YEAR, plan=plan),)
        )
    )
    return PeriodState(
        cash=TaxCashState(
            tax_year=_YEAR,
            somma_esente=SommaEsenteAccount(recognized=recognized, recovered=recovered),
            obligations=obligations,
        )
    )


def _position(closed: int) -> WithholdingPosition:
    """Return the position of a run after ``closed`` of the twelve slots.

    Returns:
        The position, settling the conguaglio on the last slot.
    """
    remaining = max(1, _SLOTS - closed)
    return WithholdingPosition(
        slots=_SLOTS, remaining=remaining, upcoming=(), settles=remaining == 1
    )


def _resolve(
    annual: Decimal | None,
    opening: PeriodState,
    rules: YearRules = _RULES,
    *,
    closed: int,
    current_year: CurrentYearTaxFacts | None = _EMPLOYMENT_ONLY,
    period: Decimal = Decimal(100),
) -> SommaEsenteOutcome:
    return resolve_somma_esente(
        _tax(annual, period),
        rules,
        opening,
        _position(closed),
        _YEAR,
        _POSTING,
        current_year,
    )


class TestBeforeTheConguaglio:
    """A run before the last slot pays its share, never more than still due."""

    def test_pays_the_share_of_the_income_of_the_run(self) -> None:
        """1,200 EUR due in the year, 100.00 on the income of the run."""
        outcome = _resolve(Decimal(1200), _opening(), closed=0)

        assert outcome.amount == Decimal("100.00")
        assert outcome.due == Decimal("1200.00")
        assert outcome.reason == "share_paid"
        assert outcome.items[0].item_id == "somma_esente_2026-12-thirteenth"
        (entry,) = outcome.entries
        assert (entry.account, entry.amount) == (AccountKind.CREDITS, Decimal(100))
        assert entry.remittance_code == "1704"

    def test_caps_the_share_at_what_is_still_due(self) -> None:
        """1,150 paid of 1,200 due: the run pays the 50 left, not 100."""
        outcome = _resolve(Decimal(1200), _opening(recognized=Decimal(1150)), closed=5)

        assert outcome.amount == Decimal(50)

    def test_a_larger_payment_pays_a_larger_share(self) -> None:
        """A tredicesima doubles the income of the run: 200.00, not 1200/12."""
        outcome = _resolve(Decimal(1200), _opening(), closed=5, period=Decimal(200))

        assert outcome.amount == Decimal(200)
        assert outcome.decisions[0].inputs["period_share"] == Decimal(200)

    def test_holds_an_excess_until_the_conguaglio(self) -> None:
        """The due fell below what was paid: nothing paid, nothing recovered."""
        outcome = _resolve(Decimal(300), _opening(recognized=Decimal(600)), closed=6)

        assert outcome.amount == _ZERO
        assert outcome.reason == "overpayment_pending_conguaglio"
        assert outcome.items == ()
        assert outcome.decisions[0].inputs["net_paid_before"] == Decimal(600)

    def test_not_due_on_income_above_the_bands(self) -> None:
        """No component: zero, with a decision saying so."""
        outcome = _resolve(None, _opening(), closed=0)

        assert outcome.amount == _ZERO
        assert outcome.due == _ZERO
        assert outcome.reason == "not_due"
        assert outcome.decisions[0].capability == "somma_esente"
        assert outcome.issues == ()

    def test_stated_income_beyond_the_employment_raises_no_issue(self) -> None:
        """With the income of the year stated, the reddito complessivo is known."""
        outcome = _resolve(Decimal(1200), _opening(), closed=0)

        assert outcome.issues == ()

    def test_unknown_income_beyond_the_employment_is_a_missing_fact(self) -> None:
        """Other income may remove the entitlement (c. 4): current_year is named."""
        outcome = _resolve(Decimal(1200), _opening(), closed=0, current_year=None)

        (issue,) = outcome.issues
        assert issue.code == "somma_esente_income_unknown"
        assert issue.status is CalculationStatus.INCOMPLETE
        assert issue.fact == "current_year"

    def test_income_facts_of_another_year_are_not_used(self) -> None:
        """Facts of 2025 do not state the reddito complessivo of 2026."""
        stale = CurrentYearTaxFacts.employment_only(_YEAR - 1, date(_YEAR - 1, 1, 1))
        outcome = _resolve(Decimal(1200), _opening(), closed=0, current_year=stale)

        assert [i.fact for i in outcome.issues] == ["current_year"]

    def test_unknown_income_matters_only_while_an_amount_is_due(self) -> None:
        """Nothing due on this employment: more income cannot make it due."""
        outcome = _resolve(None, _opening(), closed=0, current_year=None)

        assert outcome.issues == ()

    @pytest.mark.parametrize(
        "other",
        [
            replace(_EMPLOYMENT_ONLY, other_employment_income=Decimal(3000)),
            replace(_EMPLOYMENT_ONLY, exempt_regime_income=Decimal(3000)),
        ],
        ids=["other_employment_income", "exempt_regime_income"],
    )
    def test_band_is_provisional_with_income_of_other_employers(
        self, other: CurrentYearTaxFacts
    ) -> None:
        """The band of c. 4 is taken on this employer's income alone.

        Exempt income of the impatriati and researcher regimes counts in
        the reddito di lavoro dipendente of c. 4 (L. 207/2024 c. 9).
        """
        outcome = _resolve(Decimal(1200), _opening(), closed=0, current_year=other)

        (issue,) = outcome.issues
        assert issue.code == "somma_esente_band_assumed"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.fact is None


class TestAtTheConguaglio:
    """The last slot settles the balance and recovers an over-payment."""

    def test_pays_the_balance(self) -> None:
        """The last slot pays exactly the due not yet paid, cents included."""
        outcome = _resolve(
            Decimal("877.04064"),
            _opening(recognized=Decimal("809.52")),
            closed=_SLOTS - 1,
        )

        assert outcome.amount == Decimal("67.52")
        assert outcome.reason == "settled_at_conguaglio"

    def test_recovers_up_to_60_eur_in_full(self) -> None:
        """40 EUR paid in excess are recovered on the conguaglio payslip."""
        outcome = _resolve(
            Decimal(500), _opening(recognized=Decimal(540)), closed=_SLOTS - 1
        )

        assert outcome.amount == Decimal(-40)
        assert outcome.reason == "overpayment_recovered"
        assert outcome.plan is None
        assert outcome.items[0].item_id == "somma_esente_recovery_2026-12-thirteenth"
        (entry,) = outcome.entries
        assert (entry.account, entry.amount) == (
            AccountKind.CREDIT_RECOVERIES,
            Decimal(40),
        )
        assert entry.remittance_code == "1704"

    def test_recovers_above_60_eur_in_ten_installments(self) -> None:
        """150 EUR in excess: 15 EUR now, nine installments left."""
        outcome = _resolve(
            Decimal(500), _opening(recognized=Decimal(650)), closed=_SLOTS - 1
        )

        assert outcome.amount == Decimal("-15.00")
        assert outcome.reason == "overpayment_recovery_opened"
        assert outcome.plan == RecoveryPlan(
            kind=SOMMA_ESENTE_RECOVERY,
            original_amount=Decimal(150),
            installment_amount=Decimal("15.00"),
            installments_total=10,
            installments_posted=1,
        )

    def test_net_of_what_was_already_recovered(self) -> None:
        """Recovered credit is not recovered twice."""
        outcome = _resolve(
            Decimal(500),
            _opening(recognized=Decimal(540), recovered=Decimal(40)),
            closed=_SLOTS - 1,
        )

        assert outcome.amount == _ZERO
        assert outcome.reason == "settled_at_conguaglio"


class TestRunningRecovery:
    """A plan posts its installment while its residual is the excess still paid."""

    _PLAN = RecoveryPlan.create(SOMMA_ESENTE_RECOVERY, Decimal(150), 10)

    def test_posts_the_next_installment(self) -> None:
        """The plan, not the projection, sets the amount."""
        plan = self._PLAN.advance()
        opening = _opening(recognized=Decimal(650), recovered=Decimal(15), plan=plan)
        outcome = _resolve(Decimal(500), opening, closed=_SLOTS)

        assert outcome.amount == Decimal("-15.00")
        assert outcome.reason == "installment_posted"
        assert outcome.plan == plan.advance()
        assert outcome.decisions[0].inputs["recovery_in_progress"] == "true"

    def test_last_installment_closes_the_plan(self) -> None:
        """After the last installment no plan is left."""
        plan = replace(self._PLAN, installments_posted=9)
        opening = _opening(recognized=Decimal(650), recovered=Decimal(135), plan=plan)
        outcome = _resolve(Decimal(500), opening, closed=_SLOTS)

        assert outcome.amount == Decimal("-15.00")
        assert outcome.reason == "last_installment_posted"
        assert outcome.plan is None

    @pytest.mark.parametrize(
        ("annual", "amount", "left"),
        [
            pytest.param("650", "15.00", None, id="due-again"),
            pytest.param("600", "-35.00", None, id="35-in-excess"),
            pytest.param("400", "-23.50", "211.50", id="235-in-excess"),
        ],
    )
    def test_a_new_annual_due_settles_the_year_again(
        self, annual: str, amount: str, left: str | None
    ) -> None:
        """650 paid and 15 recovered: 635 against the new annual due."""
        opening = _opening(
            recognized=Decimal(650),
            recovered=Decimal(15),
            plan=self._PLAN.advance(),
        )
        outcome = _resolve(Decimal(annual), opening, closed=_SLOTS)

        assert outcome.amount == Decimal(amount)
        residual = None if outcome.plan is None else outcome.plan.residual
        assert residual == (None if left is None else Decimal(left))

    def test_a_run_before_the_conguaglio_keeps_the_plan(self) -> None:
        """The projection does not close it."""
        plan = self._PLAN.advance()
        outcome = _resolve(Decimal(900), _opening(plan=plan), closed=0)

        assert outcome.amount == Decimal("-15.00")
        assert outcome.plan == plan.advance()


class TestNotInForce:
    """Without rules and nothing paid there is nothing to decide."""

    def test_returns_an_empty_outcome(self) -> None:
        """No amount, no posting, no decision."""
        rules = _RULES.model_copy(update={"somma_esente": None})

        assert _resolve(None, _opening(), rules, closed=0) == SommaEsenteOutcome()

    def test_still_settles_what_was_paid(self) -> None:
        """Credit paid under rules no longer in force is recovered at conguaglio."""
        rules = _RULES.model_copy(update={"somma_esente": None})
        outcome = _resolve(
            None, _opening(recognized=Decimal(30)), rules, closed=_SLOTS - 1
        )

        assert outcome.amount == Decimal(-30)
        assert outcome.reason == "overpayment_recovered"


class TestLastRunOfTheEmployment:
    """On the last run of the employment nothing is left to installments."""

    def test_recovers_the_whole_excess(self) -> None:
        """150 EUR in excess are recovered at once, above 60 EUR too."""
        outcome = _resolve_on(
            InstallmentRun(final=True),
            _opening(recognized=Decimal(650)),
            closed=_SLOTS - 1,
        )

        assert outcome.amount == Decimal(-150)
        assert outcome.reason == "overpayment_recovered_at_termination"
        assert outcome.plan is None

    def test_adjustment_run_posts_the_next_installment(self) -> None:
        """A plan of 150, 15 per installment, one posted: the run posts 15."""
        plan = RecoveryPlan.create(SOMMA_ESENTE_RECOVERY, Decimal(150), 10).advance()
        outcome = _resolve_on(
            InstallmentRun(adjustment=True),
            _opening(recognized=Decimal(650), recovered=Decimal(15), plan=plan),
            closed=_SLOTS,
        )

        assert outcome.amount == Decimal("-15.00")
        assert outcome.reason == "installment_posted_adjustment_run"
        assert outcome.plan == plan.advance()


def _resolve_on(
    run: InstallmentRun, opening: PeriodState, *, closed: int
) -> SommaEsenteOutcome:
    return resolve_somma_esente(
        _tax(Decimal(500)),
        _RULES,
        opening,
        _position(closed),
        _YEAR,
        replace(_POSTING, run=run),
        _EMPLOYMENT_ONLY,
    )


# ---------------------------------------------------------------------------
# somma_esente computed but never posted to CREDITS ledger
#
# L. 160/2019 (art. 1 co. 3, as renamed): low-income workers whose reddito
# does not exceed 28,000 EUR receive a somma_esente credit that reduces IRPEF
# due.  The credit is computed inside compute_tax (visible in
# TaxComputation.components) but calculate_period never posts it to the
# CREDITS ledger account.
# Normative value for acconciatura-estetica level 3, month 6, 2026:
#   somma_esente = 834.11520 annual (computed but unposted)
#   expected CREDITS ≥ 1 EUR (any positive credit would satisfy the gate)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("identified", [True, False])
def test_the_decision_states_what_the_conguaglio_was_settled_on(
    *, identified: bool
) -> None:
    """600 paid and 100 due: 250 compensated, then 25 of the remainder recovered."""
    rules = _RULES if identified else _RULES.model_copy(update={"ruleset": None})
    outcome = resolve_somma_esente(
        _tax(Decimal(100), Decimal(40)),
        rules,
        _opening(recognized=Decimal(600)),
        _position(11),
        _YEAR,
        _POSTING,
        _EMPLOYMENT_ONLY,
        deduction=Decimal(250),
    )

    (decision,) = outcome.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == outcome.reason
    assert decision.rule == "l207-2024-art1-c4-c7"
    assert _RULES.ruleset is not None
    assert decision.rule_version == (_RULES.ruleset.version if identified else "2026")
    assert decision.amount == outcome.amount == Decimal(-275)
    assert decision.inputs == {
        "annual_due": Decimal(100),
        "period_share": Decimal(40),
        "net_paid_before": Decimal(600),
        "remaining_slots": "1",
        "recovery_in_progress": "false",
        "compensated": Decimal(250),
    }


def test_a_run_with_no_component_pays_nothing() -> None:
    """Without the annual component and nothing paid the run decides zero."""
    outcome = _resolve(None, _opening(), closed=3)

    assert outcome.amount == _ZERO
    assert outcome.decisions[0].inputs["annual_due"] == _ZERO
    assert outcome.decisions[0].inputs["period_share"] == _ZERO


def test_somma_esente_posted_to_credits() -> None:
    """low-income worker must have CREDITS > 0 from somma_esente.

    Source: L. 160/2019 art. 1 co. 3.  Worker: acconciatura-estetica level 3,
    annual reddito ≈ 19,136 EUR < 28,000 EUR threshold.
    Expected: CREDITS > 0 in any period.
    """
    result = calculate_period(
        period_request(
            month=6, ccnl="acconciatura-estetica-confartigianato", level="3"
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    tax_credits = account_total(result, AccountKind.CREDITS)
    assert tax_credits > _ZERO, (
        f"CREDITS for a low-income worker (acconciatura-estetica level 3) must "
        f"be > 0 due to the somma_esente credit (L. 160/2019); got {tax_credits}.  "
        "calculate_period posts only trattamento_integrativo to CREDITS and "
        "ignores the somma_esente component from TaxComputation."
    )
