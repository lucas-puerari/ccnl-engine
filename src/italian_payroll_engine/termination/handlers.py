"""Handlers for bilateral fund contributions and TFR settlement at cessazione."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import (
    BilateralFundEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
)
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from italian_payroll_engine.fund.health.rules import cassa_edile_inps_delta
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    EmployerContributionItem,
    TfrSettlementItem,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _require_resolution


def _handle_bilateral_fund(
    event: BilateralFundEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Handle bilateral or health fund contribution events.

    Returns:
        Handler result with employee and employer items posted to
        BILATERAL_FUND_EMPLOYEE and BILATERAL_FUND_EMPLOYER accounts, and
        the ``cassa_edile_share`` of both in the INPS base and the employee
        portion out of it in full (L. 153/1969 art. 12 c. 6 on the sums
        paid to a Cassa Edile), unless the event is out of the share; the
        employer portion in the IRPEF base when the event says so.

    Raises:
        InvalidInputError: When a lost-wage base has no matching fund rate.
    """
    employer_amount = event.employer_amount
    if event.lost_wages is not None:
        ccnl = ctx.hourly.ccnl
        fund = None if ccnl is None else ccnl.parameters.solidarity_fund
        if (
            fund is None
            or fund.additional_rate is None
            or event.fund != f"{fund.code.lower()}_additional"
        ):
            msg = "No additional solidarity-fund rate is recorded for these lost wages"
            raise InvalidInputError(
                msg,
                field="BilateralFundEvent.fund",
                feature="bilateral_fund",
            )
        employer_amount = money(event.lost_wages * fund.additional_rate)
    emp_id = f"{ctx.evt_id}_emp"
    er_id = f"{ctx.evt_id}_er"
    emp_resolution = _require_resolution(
        ctx.resolver, "employee_withholding_item", ctx.context
    )
    er_resolution = _require_resolution(
        ctx.resolver, "employer_contribution_item", ctx.context
    )
    emp_item = EmployeeWithholdingItem(
        item_id=emp_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=event.employee_amount,
    )
    er_item = EmployerContributionItem(
        item_id=er_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=employer_amount,
    )
    income = employer_amount if event.employer_amount_taxable else Decimal(0)
    share = ctx.cassa_edile_share if event.in_cassa_edile_share else Decimal(0)
    inps = cassa_edile_inps_delta(employer_amount, event.employee_amount, share)
    return EventEffect(
        items=[emp_item, er_item],
        inps_delta=money(inps),
        irpef_delta=income,
        intents=[
            PostingIntent(
                entry_id=f"bilat_emp_{ctx.evt_id}",
                source_item_id=emp_id,
                pay_item_kind="employee_withholding_item",
                account=AccountKind.BILATERAL_FUND_EMPLOYEE,
                amount=event.employee_amount,
                policy_decision_id=emp_resolution.policy_id,
            ),
            PostingIntent(
                entry_id=f"bilat_er_{ctx.evt_id}",
                source_item_id=er_id,
                pay_item_kind="employer_contribution_item",
                account=AccountKind.BILATERAL_FUND_EMPLOYER,
                amount=employer_amount,
                policy_decision_id=er_resolution.policy_id,
            ),
        ],
    )


def _handle_termination_tfr(
    event: TerminationTFREvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Handle a TFR settlement whose payout and rate the caller states.

    A settlement without a caller payout is computed after the amounts of
    the run, which accrue its last TFR quota
    (:func:`~italian_payroll_engine.severance.settlement.services.tfr_settlement`):
    this handler posts nothing for it.

    Returns:
        Handler result with TFR item posted to TFR_SETTLEMENT and
        SEPARATE_TAX, or no effect for a computed settlement.
    """
    gross, rate = event.amount, event.separate_tax_rate
    if gross is None or rate is None:
        return EventEffect()
    sep_tax = money(gross * rate)
    tfr_settle_resolution = _require_resolution(
        ctx.resolver, "tfr_settlement_item", ctx.context
    )
    item = TfrSettlementItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=gross,
    )
    return EventEffect(
        items=[item],
        intents=[
            PostingIntent(
                entry_id=f"tfr_settle_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind="tfr_settlement_item",
                account=AccountKind.TFR_SETTLEMENT,
                amount=gross,
                policy_decision_id=tfr_settle_resolution.policy_id,
            ),
            PostingIntent(
                entry_id=f"sep_tax_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind="tfr_settlement_item",
                account=AccountKind.SEPARATE_TAX,
                amount=sep_tax,
                policy_decision_id=tfr_settle_resolution.policy_id,
                remittance_code=SEVERANCE_WITHHOLDING,
            ),
        ],
    )


def _handle_tfr_advance(_event: TfrAdvanceEvent, _ctx: _EventHandlerCtx) -> EventEffect:
    """Handle an advance on the TFR, paid after the amounts of the run.

    The TFR accrued bounds it, the quota of the run included
    (:func:`~italian_payroll_engine.severance.advance.services.pay_tfr`): this handler
    posts nothing.

    Returns:
        No effect.
    """
    return EventEffect()
