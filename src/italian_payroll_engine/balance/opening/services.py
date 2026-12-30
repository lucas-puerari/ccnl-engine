"""The state that opens a run after balances imported from another provider.

:meth:`~italian_payroll_engine.api.PayrollEngine.import_opening_balances` checks
the :class:`~italian_payroll_engine.balance.opening.provider.services.OpeningBalances`
and maps them here onto the competence and tax cash state.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import (
    EarningsYtd,
    FringeYtd,
    RegimeCapAccount,
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.extra_month.balance.models import windows_known_from
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.tax_credit.account.models import (
    SommaEsenteAccount,
    TrattamentoAccount,
    UlterioreDetrazioneAccount,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.opening.provider.services import OpeningBalances

__all__ = ["opening_state"]


def opening_state(balances: OpeningBalances) -> PeriodState:
    """Return the state bound to ``balances.tax_year`` that opens the next run.

    Returns:
        The competence and cash state carrying the imported obligations.
    """
    cash = TaxCashState(
        tax_year=balances.tax_year,
        payments=balances.payments,
        earnings=EarningsYtd(
            gross=balances.gross,
            taxable=balances.taxable,
            inps_employee=balances.inps_employee,
            pension_deducted=balances.pension_deducted,
            renewal_taxed=balances.renewal_taxed,
            nurse_overtime_taxed=balances.nurse_overtime_taxed,
        ),
        fringe=FringeYtd(
            value=balances.fringe_value, taxed=balances.fringe_taxed, pdr=balances.pdr
        ),
        tax=TaxYtd(
            irpef=balances.irpef_withheld,
            surtax=balances.surtax_withheld,
            municipal_advance=balances.municipal_advance_withheld,
            regional_settled=balances.regional_settled,
            municipal_settled=balances.municipal_settled,
        ),
        trattamento=TrattamentoAccount(
            recognized=balances.trattamento_recognized,
            recovered=balances.trattamento_recovered,
            due=balances.trattamento_due,
            reason=balances.trattamento_reason,
        ),
        somma_esente=SommaEsenteAccount(
            recognized=balances.somma_esente_recognized,
            recovered=balances.somma_esente_recovered,
            due=balances.somma_esente_due,
            reason=balances.somma_esente_reason,
        ),
        ulteriore_detrazione=UlterioreDetrazioneAccount(
            recognized=balances.ulteriore_recognized,
            recovered=balances.ulteriore_recovered,
            due=balances.ulteriore_due,
            reason=balances.ulteriore_reason,
        ),
        work_time_regime=RegimeCapAccount(used=balances.work_time_regime_used),
        shortfall=WithholdingShortfall(
            irpef=balances.irpef_shortfall,
            surtax=balances.surtax_shortfall,
            credit_recovery=balances.credit_recovery_shortfall,
        ),
        obligations=_obligations(balances),
        employment_spells=balances.employment_spells,
    )
    return PeriodState(accrual=_accrual(balances), cash=cash)


def _accrual(balances: OpeningBalances) -> EmploymentAccrualState:
    """Return the competence state of ``balances``.

    Returns:
        The runs closed, the INPS bases, the sickness episodes, known
        from 1 January of the tax year unless the balances state a day, and
        the TFR quotas, known from the year after the import unless the
        balances state them, the leave balances, unknown unless the
        balances state them, and no extra-month window, known from the
        month after the last run imported.
    """
    runs = (*balances.competence_runs, *(p.run_id for p in balances.payments))
    windows = balances.extra_month_windows
    return EmploymentAccrualState(
        competence_runs=runs,
        extra_month_windows=tuple(w.window() for w in windows or ()),
        extra_month_windows_known_from=(
            windows_known_from(runs) if windows is None else None
        ),
        inps_bases=balances.inps_bases,
        sickness_episodes=balances.sickness_episodes,
        entry_absence_days=tuple(sorted(set(balances.entry_absence_days))),
        entry_absence_hours=balances.entry_absence_hours,
        tfr_quotas=balances.tfr_quotas or (),
        tfr_quotas_known_from=(
            balances.tax_year + 1 if balances.tfr_quotas is None else None
        ),
        sickness_known_from=(
            date(balances.tax_year, 1, 1)
            if balances.sickness_known_from is None
            else balances.sickness_known_from
        ),
        leave=(
            LeaveAccount(known=False, insurer_ferie=balances.insurer_ferie)
            if balances.leave_balances is None
            else LeaveAccount(
                balances.leave_balances, insurer_ferie=balances.insurer_ferie
            )
        ),
    )


def _obligations(balances: OpeningBalances) -> EmploymentObligations:
    deferred = balances.deferred_shortfall
    return EmploymentObligations(
        recoveries=balances.recoveries,
        surtax=balances.surtax_obligations,
        deferred_shortfall=() if deferred is None else (deferred,),
        net_pay_debt=balances.net_pay_debt,
    )
