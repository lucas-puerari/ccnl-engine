"""Every account of the state moves by what one run adds to it.

A January paid state with a non-zero figure in each account, then a February
regular run with a different figure for each addition, so a swapped, dropped
or subtracted amount shows.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    RegimeCapAccount,
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.closing.services import RunOutcome, closing_state
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    ULTERIORE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.spell.models import EmploymentSpell
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.irpef.prior.rules import PriorTotals
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pension_fund.rules import PensionContribution
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.surtax.conguaglio.rules import ConguaglioSurtax
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
    SurtaxPart,
)
from italian_payroll_engine.surtax.rules import RunSurtax
from italian_payroll_engine.tax_credit.account.models import (
    SommaEsenteAccount,
    TrattamentoAccount,
    UlterioreDetrazioneAccount,
)
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.tax_credit.somma_esente.services import SommaEsenteOutcome
from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
    UlterioreSettlement,
)
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Installment,
    Form730Kind,
)
from italian_payroll_engine.withholding.deferral.inputs import DeferredShortfall

_D = Decimal
_JANUARY = PaymentId(PayrollRun.regular(2026, 1).identifier, date(2026, 1, 27))
_FEBRUARY = PaymentId(PayrollRun.regular(2026, 2).identifier, date(2026, 2, 27))
_SPELL = EmploymentSpell(date(2026, 1, 1), date(2026, 12, 31), fixed_term=False)


def _entry(account: AccountKind, amount: str, kind: str = "x_item") -> LedgerEntry:
    return LedgerEntry(
        entry_id=f"{account.value}-{amount}",
        competence_period=CompetencePeriod(year=2026, month=2),
        payment_date=_FEBRUARY.payment_date,
        pay_item_id="item",
        pay_item_kind=kind,
        account=account,
        amount=_D(amount),
        source_item_id="item",
        policy_decision_id="policy",
    )


def _plan(kind: str, amount: int) -> RecoveryPlan:
    return RecoveryPlan(kind, _D(amount), _D(amount) / 10, 10, 0)


def _decision(capability: str, reason: str, amount: str) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="rule",
        rule_version="2026",
        amount=_D(amount),
    )


def _opening(*, conguaglio: bool = False) -> PeriodState:
    return PeriodState(
        accrual=EmploymentAccrualState(competence_runs=(_JANUARY.run_id,)),
        cash=TaxCashState(
            tax_year=2026,
            payments=(_JANUARY,),
            conguaglio=_JANUARY if conguaglio else None,
            earnings=EarningsYtd(_D(1000), _D(900), _D(90), _D(40), _D(30), _D(20)),
            fringe=FringeYtd(_D(500), _D(200), _D(100)),
            tax=TaxYtd(_D(200), _D(50), _D(10), _D(5), _D(4)),
            trattamento=TrattamentoAccount(recognized=_D(100)),
            somma_esente=SommaEsenteAccount(recognized=_D(80)),
            ulteriore_detrazione=UlterioreDetrazioneAccount(recognized=_D(60)),
            work_time_regime=RegimeCapAccount(used=_D(70)),
            obligations=EmploymentObligations(
                recoveries=(RecoveryObligation(2026, _plan(ULTERIORE_RECOVERY, 500)),)
            ),
        ),
    )


def _outcome(payment: PaymentId = _FEBRUARY) -> RunOutcome:
    surtax_plan = RecoveryPlan("municipal_advance", _D(20), _D(10), 2, 0)
    amounts = _PeriodAmounts(
        monthly_gross=_D(2000),
        inps_employee=_D("183.80"),
        inps_employer=_D(0),
        tfr=TfrAccrual(quota=_D(140)),
        period_irpef=_D(300),
        period_tratt=_D(100),
        period_surtax=_D(25),
        period_taxable=_D(1800),
        period_substitute_tax=_D(0),
        pdr_eligible=_D(50),
        surtax=RunSurtax(
            parts=(SurtaxPart(SurtaxComponent.MUNICIPAL_ADVANCE, 2026, _D(25)),),
            refund=_D(3),
            obligations=(
                SurtaxObligation(
                    SurtaxComponent.MUNICIPAL_ADVANCE, 2026, "H501", surtax_plan
                ),
            ),
            conguaglio=ConguaglioSurtax(
                regional_settled=_D(7),
                municipal_settled=_D(6),
                advance_refunded=_D(2),
            ),
        ),
        decisions=(
            _decision("other_capability", "other_reason", "999"),
            _decision("trattamento_integrativo", "in_band", "1200"),
        ),
        ulteriore=UlterioreSettlement(
            amount=_D(20),
            due=_D(300),
            reason="ulteriore_due",
            plan=_plan(ULTERIORE_RECOVERY, 200),
        ),
        pension=PensionContribution(None, _D(0), _D(0), _D(0), _D(0), _D(55)),
        prior=PriorTotals(irpef_withheld=_D(11), trattamento_paid=_D(12)),
    )
    return RunOutcome(
        tax_year=2026,
        conguaglio=False,
        payment=payment,
        entries=(
            _entry(AccountKind.CASH_EARNINGS, "2000"),
            _entry(AccountKind.EMPLOYEE_CONTRIBUTIONS, "183.80"),
            _entry(AccountKind.TFR_ACCRUAL, "140"),
            _entry(AccountKind.TFR_SETTLEMENT, "1", "tfr_settlement_item"),
        ),
        period_inps_base=_D(2000),
        amounts=amounts,
        events=_EventTotals(
            _D(0),
            _D(0),
            _D(0),
            fringe_value=_D(70),
            fringe_inps=_D(0),
            fringe_irpef=_D(30),
            substitute_base=_D(0),
            renewal_taxed=_D(8),
            nurse_overtime_taxed=_D(6),
            work_time_cap_used=_D(15),
            sickness_episodes=(
                SicknessEpisode("s1", date(2026, 2, 2), date(2026, 2, 4)),
            ),
            leave=LeaveAccount(known=False),
        ),
        somma_esente=SommaEsenteOutcome(
            amount=_D(9),
            due=_D(200),
            reason="somma_due",
            plan=_plan("somma_esente", 300),
            prior_paid=_D(3),
        ),
        recovery_plan=_plan("trattamento_integrativo", 100),
        carried=(RecoveryObligation(2025, _plan("somma_esente", 400)),),
        shortfall=WithholdingShortfall(irpef=_D(13)),
        deferred=(
            DeferredShortfall(2025, date(2026, 1, 10), date(2025, 12, 1), _D(50)),
        ),
        personal_withholdings=(WithheldToDate("g1", _D(100)),),
        form730=(Form730Installment(Form730Kind.IRPEF_BALANCE, 2026, 7, _D(40)),),
        additional_ivs=_D(4),
        employment_spells=(_SPELL,),
        entry_absences=(
            (date(2026, 2, 3),),
            ((date(2026, 2, 5), _D(2)),),
        ),
        notice_spans=(
            ((date(2026, 2, 9), date(2026, 2, 10)),),
            ((date(2026, 2, 11), date(2026, 2, 12)),),
        ),
        tfr_advances=(TfrAdvancePaid(date(2026, 2, 10), _D(100)),),
        windows=(
            ExtraMonthWindow(ExtraMonthKind.THIRTEENTH, 2026, date(2026, 2, 28), _D(2)),
        ),
        net_pay_debt=_D(17),
    )


def test_the_year_to_date_accounts_add_the_run() -> None:
    """Each account is the opening figure plus what February adds.

    Gross 1000 + 2000; taxable 900 + 1800; INPS 90 + 183.80; pension 40 + 55;
    renewal 30 + 8; nurses 20 + 6.  Fringe 500 + 70, taxed 200 + 30, PdR
    100 + 50.  IRPEF 200 + 300 + 11 of earlier employers; surtax 50 + 25 - 3
    refunded; acconto 10 + 25 withheld for 2026 - 2 refunded; regional 5 + 7;
    municipal 4 + 6.  Trattamento 100 + 12 + 100; somma 80 + 3 + 9;
    ulteriore 60 + 20; night and holiday cap 70 + 15.
    """
    cash = closing_state(_opening(), _outcome()).cash

    assert (cash.tax_year, cash.payments) == (2026, (_JANUARY, _FEBRUARY))
    assert cash.earnings == EarningsYtd(
        _D(3000), _D(2700), _D("273.80"), _D(95), _D(38), _D(26)
    )
    assert cash.fringe == FringeYtd(_D(570), _D(230), _D(150))
    assert cash.tax == TaxYtd(_D(511), _D(72), _D(33), _D(12), _D(10))
    assert cash.trattamento == TrattamentoAccount(
        recognized=_D(212), due=_D(1200), reason="in_band"
    )
    assert cash.somma_esente == SommaEsenteAccount(
        recognized=_D(92), due=_D(200), reason="somma_due"
    )
    assert cash.ulteriore_detrazione == UlterioreDetrazioneAccount(
        recognized=_D(80), due=_D(300), reason="ulteriore_due"
    )
    assert cash.work_time_regime == RegimeCapAccount(used=_D(85))
    assert cash.shortfall == WithholdingShortfall(irpef=_D(13))
    assert cash.employment_spells == (_SPELL,)


def test_the_obligations_carry_what_the_run_leaves_running() -> None:
    """Carried first, then trattamento, somma esente and the new ulteriore plan."""
    outcome = _outcome()

    obligations = closing_state(_opening(), outcome).cash.obligations

    assert obligations.recoveries == (
        *outcome.carried,
        RecoveryObligation(2026, _plan("trattamento_integrativo", 100)),
        RecoveryObligation(2026, _plan("somma_esente", 300)),
        RecoveryObligation(2026, _plan(ULTERIORE_RECOVERY, 200)),
    )
    assert obligations.surtax == outcome.amounts.surtax.obligations
    assert obligations.deferred_shortfall == outcome.deferred
    assert obligations.personal_withholdings == outcome.personal_withholdings
    assert obligations.form730 == outcome.form730
    assert obligations.net_pay_debt == _D(17)


def test_the_competence_history_records_the_run() -> None:
    """February joins with its bases, leave, absences, spans and TFR.

    The TFR accrued with the employer is the 140 of the accrual entry.
    """
    outcome = _outcome()

    closed = closing_state(_opening(), outcome)

    accrual = closed.accrual
    assert accrual.competence_runs == (_JANUARY.run_id, _FEBRUARY.run_id)
    base = accrual.inps_base(2026)
    assert (base.own, base.additional_ivs) == (_D(2000), _D(4))
    assert accrual.sickness_episodes == outcome.events.sickness_episodes
    assert accrual.extra_month_windows == outcome.windows
    quota = accrual.tfr_quota(2026)
    assert quota is not None
    assert (quota.amount, quota.advances) == (_D(140), outcome.tfr_advances)
    assert accrual.leave == LeaveAccount(known=False)
    assert accrual.entry_absence_days == (date(2026, 2, 3),)
    assert accrual.entry_absence_hours == ((date(2026, 2, 5), _D(2)),)
    assert accrual.ferie_spans == ((date(2026, 2, 9), date(2026, 2, 10)),)
    assert accrual.injury_spans == ((date(2026, 2, 11), date(2026, 2, 12)),)
    assert closed.termination.tfr_settled_by == _FEBRUARY.run_id
    assert closed.termination.notice_paid_by is None


def test_a_run_without_credit_decisions_keeps_the_entitlement_and_plan() -> None:
    """No trattamento decision and no ulteriore settlement: the state's stay."""
    outcome = _outcome()
    amounts = replace(outcome.amounts, decisions=(), ulteriore=None, pension=None)
    opening = _opening()
    opening = replace(
        opening,
        cash=replace(
            opening.cash,
            trattamento=TrattamentoAccount(
                recognized=_D(100), due=_D(700), reason="earlier"
            ),
        ),
    )

    cash = closing_state(opening, replace(outcome, amounts=amounts)).cash

    assert (cash.trattamento.due, cash.trattamento.reason) == (_D(700), "earlier")
    assert cash.ulteriore_detrazione == UlterioreDetrazioneAccount(recognized=_D(60))
    assert cash.earnings.pension_deducted == _D(40)
    assert cash.obligations.recoveries[-1] == RecoveryObligation(
        2026, _plan(ULTERIORE_RECOVERY, 500)
    )


@pytest.mark.parametrize(
    ("payment", "conguaglio"),
    [
        (_FEBRUARY, None),
        (
            PaymentId(PayrollRun.adjustment(2026, 1).identifier, date(2026, 2, 27)),
            _JANUARY,
        ),
    ],
    ids=["a_run_with_a_slot_reopens", "an_adjustment_keeps_it"],
)
def test_the_conguaglio_after_a_later_payment(
    payment: PaymentId, conguaglio: PaymentId | None
) -> None:
    """Only a payment that takes a withholding slot undoes the settled one."""
    closed = closing_state(_opening(conguaglio=True), _outcome(payment))

    assert closed.cash.conguaglio == conguaglio
