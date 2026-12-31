"""Settlement of extra-month ratei on a run, as extra-month earnings.

When the employment ends before an extra month's payment month, the ratei
accrued up to the termination are paid on the last regular run as
extra-month earnings (``it/earning/extra_month`` policy: ordinary IRPEF,
INPS and TFR base, less the allowances the CCNL keeps out of the TFR).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.offset.services import offset_fourteenth
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import ExtraMonthEarning, PayItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _ZERO,
    _apply_extra_month_policy,
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.offset.models import (
        FourteenthPriorExtraOffset,
    )
    from italian_payroll_engine.pay_item.facade import CompetencePeriod
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver

__all__ = ["ExtraMonthSettlement", "settle_extra_months"]

_EXTRA_KIND = "extra_month_earning"


@dataclass(frozen=True)
class ExtraMonthSettlement:
    """Earnings of the ratei liquidated on a run and the bases they enter.

    Attributes:
        items: One extra-month earning per settled extra month.
        entries: Cash-earning ledger entries of the items.
        inps_base: Amount entering the INPS contribution base.
        tfr_base: Amount entering the TFR base.
        irpef_base: Amount entering the ordinary IRPEF base.
        issues: Facts missing to settle an amount.
        renewal_taxed: Renewal increment taken out of the ordinary base and
            taxed at 5%.
        renewal: Decision of the renewal regime on the minimo.
    """

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    inps_base: Decimal = _ZERO
    tfr_base: Decimal = _ZERO
    irpef_base: Decimal = _ZERO
    issues: tuple[CalculationIssue, ...] = ()
    renewal_taxed: Decimal = _ZERO
    renewal: CalculationDecision | None = None

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the settled amounts added to its bases.

        Returns:
            A copy of ``totals`` with larger INPS, TFR and IRPEF bases and
            the issues.
        """
        return replace(
            totals,
            inps_base=totals.inps_base + self.inps_base,
            tfr_base=totals.tfr_base + self.tfr_base,
            irpef_base=totals.irpef_base + self.irpef_base,
            issues=totals.issues + self.issues,
            renewal_taxed=totals.renewal_taxed + self.renewal_taxed,
            renewal=self.renewal or totals.renewal,
        )


def settle_extra_months(
    settlements: tuple[ExtraMonthAccrual, ...],
    chain: MonthlyPayChain,
    competence_period: CompetencePeriod,
    payment_date: date,
    run_id: str,
    resolver: PolicyResolver,
    context: PolicyContext,
    fourteenth_offset: FourteenthPriorExtraOffset | None = None,
    employment: EmploymentPeriod | None = None,
    prior_extra_month_amount: Decimal | None = None,
    *,
    chains: tuple[MonthlyPayChain, ...] = (),
) -> ExtraMonthSettlement:
    """Pay the ratei of ``settlements`` on this run.

    Each extra month pays ``chain``, or its own entry of ``chains`` when
    given (one per settlement), restricted to the allowances of that extra
    month, every component scaled by the accrued fraction and rounded to
    cents.  A settlement with no qualifying month pays nothing.

    Returns:
        The earnings, their ledger entries and the bases they enter.
    """
    due = [
        (
            accrual,
            offset_fourteenth(
                _scaled(chains[i] if chains else chain, accrual),
                (
                    fourteenth_offset
                    if accrual.kind is ExtraMonthKind.FOURTEENTH
                    else None
                ),
                employment,
                prior_extra_month_amount,
                accrual.fraction,
            ),
        )
        for i, accrual in enumerate(settlements)
        if accrual.accrued > 0
    ]
    if not due:
        return ExtraMonthSettlement()
    resolution = _require_resolution(resolver, _EXTRA_KIND, context)
    treatment = _treatment_from_resolution(resolution)
    items: list[PayItem] = []
    entries: list[LedgerEntry] = []
    for accrual, scaled in due:
        gross = _gross(scaled)
        item_id = _item_id(accrual, run_id, due)
        items.append(
            ExtraMonthEarning(
                item_id=item_id,
                competence_period=competence_period,
                payment_date=payment_date,
                quantity=accrual.fraction,
                amount=gross,
                month_number=14 if accrual.kind is ExtraMonthKind.FOURTEENTH else 13,
                source=f"ratei: {accrual.accrued}/12",
            )
        )
        entries.append(
            _make_entry(
                item_id,
                item_id,
                _EXTRA_KIND,
                competence_period,
                payment_date,
                AccountKind.CASH_EARNINGS,
                gross,
                policy_id=resolution.policy_id,
            )
        )
    total = sum((_gross(scaled) for _, scaled in due), _ZERO)
    # The allowances outside the TFR base (an EDR) stay out of it in the
    # ratei too, as in an extra-month run.
    excluded = sum((scaled.tfr_excluded_total for _, scaled in due), _ZERO)
    return ExtraMonthSettlement(
        items=tuple(items),
        entries=tuple(entries),
        inps_base=total if treatment.inps else _ZERO,
        tfr_base=total - excluded if treatment.tfr else _ZERO,
        irpef_base=total if treatment.irpef else _ZERO,
    )


def _item_id(
    accrual: ExtraMonthAccrual,
    run_id: str,
    due: list[tuple[ExtraMonthAccrual, MonthlyPayChain]],
) -> str:
    """Return the item id of the ratei of ``accrual`` settled on ``run_id``.

    Returns:
        ``extra_month_<kind>_<run>``; a window closed before a later window
        of its kind settled on the same run adds the month its window ends.
    """
    later = any(
        a.kind is accrual.kind and a.window.end > accrual.window.end for a, _ in due
    )
    if later:
        return f"extra_month_{accrual.kind.value}_{accrual.window.end:%Y-%m}_{run_id}"
    return f"extra_month_{accrual.kind.value}_{run_id}"


def _scaled(chain: MonthlyPayChain, accrual: ExtraMonthAccrual) -> MonthlyPayChain:
    """Return ``chain`` scaled to the ratei of ``accrual``.

    Returns:
        The extra-month components of the ratei.
    """
    return _apply_extra_month_policy(chain, accrual.kind.value, accrual.fraction)


def _gross(scaled: MonthlyPayChain) -> Decimal:
    """Return the gross of the scaled extra-month components.

    Returns:
        Sum of the components.
    """
    return money(scaled.base + scaled.seniority + scaled.allowances_total)
