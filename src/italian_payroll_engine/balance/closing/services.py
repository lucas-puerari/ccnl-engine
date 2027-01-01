"""Closing state of a run: advance the accrual state and the tax cash state."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    RegimeCapAccount,
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.closing.rules import held_tfr, settled
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    ULTERIORE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.errors import DataIntegrityError, InvalidInputError
from italian_payroll_engine.irpef.prior.rules import surtax_withheld, with_recognized
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _sum_ledger

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.balance.competence.validators import Span
    from italian_payroll_engine.calendar.payment.models import PaymentId
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.employment.spell.models import EmploymentSpell
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.personal_withholding.models import WithheldToDate
    from italian_payroll_engine.run.models import PayrollRunId
    from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
    from italian_payroll_engine.tax_credit.somma_esente.services import (
        SommaEsenteOutcome,
    )
    from italian_payroll_engine.withholding.assistance.inputs import Form730Installment
    from italian_payroll_engine.withholding.deferral.inputs import (
        DeferredShortfall,
    )

_ZERO = Decimal(0)
_TRATTAMENTO = "trattamento_integrativo"


def _decision_of(
    decisions: tuple[CalculationDecision, ...], capability: str
) -> CalculationDecision | None:
    """Return the decision of ``capability`` among ``decisions``, if any.

    Returns:
        The first matching decision, or ``None``.
    """
    return next((d for d in decisions if d.capability == capability), None)


@dataclass(frozen=True)
class RunOutcome:
    """What one run adds to the state it opened with.

    Attributes:
        tax_year: Tax year the run is attributed to.
        conguaglio: Whether the payment leaves no withholding slot of its
            tax year unpaid, so it settles the conguaglio.
        payment: The payment the run closes: its run and payment date.
        entries: Every ledger entry of the run.
        period_inps_base: INPS base of the run.
        amounts: Monetary amounts of the run.
        events: Aggregated totals of the variable events.
        somma_esente: Somma esente of the run, with its recovery plan.
        recovery_plan: Trattamento integrativo plan of the current tax year
            after the run, if any.
        carried: Recoveries of earlier tax years still running after it.
        shortfall: IRPEF and surtax not yet withheld after the run.
        deferred: IRPEF of conguagli deferred on written request, still to
            withhold after the run.
        personal_withholdings: Amount withheld to date per garnishment or
            salary assignment after the run.
        form730: Installments of 730-4 statements a later pay settles.
        additional_ivs: Additional 1% IVS the run withheld, negative when
            its conguaglio gave some back.
        history_known: Whether the closing state holds the history of the
            employment: ``False`` when the run opened without it, or when
            its conguaglio could not determine the surtax for lack of the
            residence; every run that descends from it then blocks.
        employment_spells: Employment spells of the tax year after the
            run, the run's included.
        entry_absences: Entry absence days and hours after the run, ``None``
            to keep the state's.
        uncomputed: Runs of the year left out, added to the state's unless closed.
        windows: Extra-month windows after the run, ``None`` to keep them.
        notice_spans: Ferie and work injury spans after the run, ``None`` to
            keep the state's.
        tfr_advances: Advances on the TFR the run paid.
        net_pay_debt: Payroll debt to carry to the next run.
    """

    tax_year: int
    conguaglio: bool
    payment: PaymentId
    entries: tuple[LedgerEntry, ...]
    period_inps_base: Decimal
    amounts: _PeriodAmounts
    events: _EventTotals
    somma_esente: SommaEsenteOutcome
    recovery_plan: RecoveryPlan | None
    carried: tuple[RecoveryObligation, ...]
    shortfall: WithholdingShortfall = field(default_factory=WithholdingShortfall)
    deferred: tuple[DeferredShortfall, ...] = ()
    personal_withholdings: tuple[WithheldToDate, ...] = ()
    form730: tuple[Form730Installment, ...] = ()
    additional_ivs: Decimal = _ZERO
    history_known: bool = True
    employment_spells: tuple[EmploymentSpell, ...] = ()
    entry_absences: tuple[tuple[date, ...], tuple[tuple[date, Decimal], ...]] | None = (
        None
    )
    uncomputed: tuple[PayrollRunId, ...] = ()
    windows: tuple[ExtraMonthWindow, ...] | None = None
    notice_spans: tuple[tuple[Span, ...], tuple[Span, ...]] | None = None
    tfr_advances: tuple[TfrAdvancePaid, ...] = ()
    net_pay_debt: Decimal = _ZERO


def closing_state(opening: PeriodState, outcome: RunOutcome) -> PeriodState:
    """Return the state after the run described by ``outcome``.

    Returns:
        The opening state advanced by the run: its competence run closed in
        the accrual state, its payment and amounts added to the tax cash
        state.  The obligations
        hold the carried recoveries still running, then the recoveries of
        the current tax year running after the run: trattamento integrativo
        first, then somma esente, then the ulteriore detrazione, whose
        installments are posted by the adjustment runs of the tax year and
        the runs of the next one; then the surtax still to withhold, the
        IRPEF deferred on written request and the amount withheld to date
        per personal withholding.  After the last run of the employment no
        recovery, no surtax, no deferral and no personal withholding is
        left.

    Raises:
        DataIntegrityError: When the advanced state breaks an invariant of
            the accrual or tax cash state, e.g. a negative YTD total or a
            run closed twice: the run produced a state no payslip can
            carry.  The opening state was validated before the run, so
            this is an engine fault, not a caller input error.
    """
    try:
        return _advance(opening, outcome)
    except (ValueError, InvalidInputError) as exc:
        msg = f"Closing state rejected: {exc}"
        raise DataIntegrityError(msg) from exc


def _advance(opening: PeriodState, outcome: RunOutcome) -> PeriodState:
    """Return ``opening`` advanced by ``outcome``; see :func:`closing_state`.

    Returns:
        The advanced state; its constructors validate it.
    """
    somma = outcome.somma_esente
    ulteriore = outcome.amounts.ulteriore
    ulteriore_plan = (
        opening.cash.obligations.recovery_of(outcome.tax_year, ULTERIORE_RECOVERY)
        if ulteriore is None
        else ulteriore.plan
    )
    current = tuple(
        RecoveryObligation(tax_year=outcome.tax_year, plan=plan)
        for plan in (outcome.recovery_plan, somma.plan, ulteriore_plan)
        if plan is not None
    )
    obligations = EmploymentObligations(
        recoveries=outcome.carried + current,
        surtax=outcome.amounts.surtax.obligations,
        deferred_shortfall=outcome.deferred,
        personal_withholdings=outcome.personal_withholdings,
        form730=outcome.form730,
        net_pay_debt=outcome.net_pay_debt,
    )
    accrual = opening.accrual.after(
        outcome.payment.run_id,
        outcome.period_inps_base,
        outcome.events.sickness_episodes,
        outcome.additional_ivs,
        tfr_quota=held_tfr(outcome.entries),
        tfr_advances=outcome.tfr_advances,
        leave=outcome.events.leave,
        entry_absences=outcome.entry_absences,
        windows=outcome.windows,
        notice_spans=outcome.notice_spans,
    )
    uncomputed = {*opening.uncomputed_runs, *outcome.uncomputed}
    return PeriodState(
        accrual=accrual,
        cash=_closing_cash(opening.cash, outcome, obligations),
        history_known=outcome.history_known,
        uncomputed_runs=tuple(uncomputed - set(accrual.competence_runs)),
        termination=settled(
            opening.termination, outcome.payment.run_id, outcome.entries
        ),
    )


def _closing_tax(op: TaxCashState, outcome: RunOutcome) -> TaxYtd:
    """Return the tax withheld YTD after the run.

    The surtax refunded by the conguaglio lowers the surtax withheld, and
    the acconto or saldo it was taken from.  The IRPEF and the surtax the
    conguaglio takes in from earlier employments of the year join those
    withheld, as the CU of the year totals them.

    Returns:
        The IRPEF, surtax and municipal acconto withheld after the run.
    """
    amounts = outcome.amounts
    surtax = amounts.surtax
    settled = surtax.conguaglio
    advance = surtax.advance_withheld(amounts.period_surtax, outcome.tax_year)
    tax = surtax_withheld(op.tax, amounts.prior)
    return TaxYtd(
        irpef=tax.irpef + amounts.period_irpef + amounts.prior.irpef_withheld,
        surtax=tax.surtax + amounts.period_surtax - surtax.refund,
        municipal_advance=tax.municipal_advance + advance - settled.advance_refunded,
        regional_settled=tax.regional_settled + settled.regional_settled,
        municipal_settled=tax.municipal_settled + settled.municipal_settled,
    )


def _closing_cash(
    op: TaxCashState, outcome: RunOutcome, obligations: EmploymentObligations
) -> TaxCashState:
    """Return the tax cash state ``op`` advanced by the payment ``outcome``.

    Returns:
        The advanced state; its constructors validate it.
    """
    amounts = outcome.amounts
    events = outcome.events
    entries = outcome.entries
    somma = outcome.somma_esente
    tratt = _decision_of(amounts.decisions, _TRATTAMENTO)
    slot = outcome.payment.run_id.kind.consumes_withholding_slot
    return TaxCashState(
        tax_year=outcome.tax_year,
        payments=(*op.payments, outcome.payment),
        conguaglio=(
            outcome.payment if outcome.conguaglio else None if slot else op.conguaglio
        ),
        earnings=EarningsYtd(
            gross=op.earnings.gross + _sum_ledger(entries, AccountKind.CASH_EARNINGS),
            taxable=op.earnings.taxable + amounts.period_taxable,
            inps_employee=op.earnings.inps_employee
            + _sum_ledger(entries, AccountKind.EMPLOYEE_CONTRIBUTIONS),
            pension_deducted=op.earnings.pension_deducted
            + (_ZERO if amounts.pension is None else amounts.pension.deductible),
            renewal_taxed=op.earnings.renewal_taxed + events.renewal_taxed,
            nurse_overtime_taxed=(
                op.earnings.nurse_overtime_taxed + events.nurse_overtime_taxed
            ),
        ),
        fringe=FringeYtd(
            value=op.fringe.value + events.fringe_value,
            taxed=op.fringe.taxed + events.fringe_irpef,
            pdr=op.fringe.pdr + amounts.pdr_eligible,
        ),
        tax=_closing_tax(op, outcome),
        # The trattamento earlier employments paid joins the year's (art. 23
        # c. 4 DPR 600/1973), as the CU totals it.
        trattamento=replace(
            op.trattamento,
            recognized=op.trattamento.recognized + amounts.prior.trattamento_paid,
        ).after(
            amounts.period_tratt,
            None if tratt is None else tratt.amount,
            None if tratt is None else tratt.reason_code,
        ),
        somma_esente=with_recognized(op.somma_esente, somma.prior_paid).after(
            somma.amount, somma.due, somma.reason
        ),
        ulteriore_detrazione=(
            op.ulteriore_detrazione
            if amounts.ulteriore is None
            else op.ulteriore_detrazione.after(
                amounts.ulteriore.amount,
                amounts.ulteriore.due,
                amounts.ulteriore.reason,
            )
        ),
        work_time_regime=RegimeCapAccount(
            used=op.work_time_regime.used + events.work_time_cap_used
        ),
        shortfall=outcome.shortfall,
        obligations=obligations,
        employment_spells=outcome.employment_spells,
    )
