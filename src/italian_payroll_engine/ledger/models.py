"""Payroll ledger entries with logical accounts per pay-item type.

The ledger records every monetary event in a pay period as a ``LedgerEntry``
posted to one of the ``AccountKind`` buckets.  Net and employer cost
are derived from the posted component balances; they are not recorded as
dedicated summary entries.

This module intentionally carries no business logic — it is pure bookkeeping
infrastructure.  Fiscal rules, contribution rules, and the orchestrator are
responsible for deciding which account each item belongs to.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.pay_item.facade import CompetencePeriod

# ---------------------------------------------------------------------------
# Domain primitives
# ---------------------------------------------------------------------------

#: All monetary amounts in this package are EUR, represented as Decimal.
type Money = Decimal


class AccountKind(StrEnum):
    """The twenty-three logical accounts that partition a payroll pay period.

    The three ``PENSION_FUND`` accounts hold what is paid to a complementary
    pension fund: the employee contribution withheld, the employer
    contribution and the TFR paid to the fund instead of accruing in the
    company.  ``TFR_TREASURY_FUND`` holds the TFR the employer pays monthly
    to the Fondo Tesoreria INPS (L. 296/2006 art. 1 c. 756) instead of
    accruing it in the company.  ``PERSONAL_WITHHOLDINGS`` holds what the
    employer withholds from the net pay for a third party: a garnishment, a
    salary assignment or a delegation
    (:mod:`~italian_payroll_engine.personal_withholding.services`).

    Every entry of the tax and credit accounts is non-negative; the account
    gives the direction:

    - ``ORDINARY_TAX``: IRPEF withheld, before any credit is offset;
    - ``TAX_REFUNDS``: IRPEF refunded to the worker by the conguaglio;
    - ``SURTAX``: regional and municipal surtax withheld;
    - ``SURTAX_REFUNDS``: surtax withheld above what the conguaglio finds
      due (usually the municipal acconto), given back;
    - ``CREDITS``: amounts paid to the worker that the withholding agent
      recovers as an F24 credit (trattamento integrativo, somma esente);
    - ``CREDIT_RECOVERIES``: those amounts, or an ulteriore detrazione of
      an earlier year, taken back from the worker;
    - ``CREDIT_RECOVERY_SHORTFALL``: a recovery of the run the pay could
      not cover, given back on the payslip and carried to the next runs.

    ``NET_PAY_SHORTFALL`` adds the employer-funded difference to net pay;
    ``NET_PAY_DEBT_RECOVERY`` deducts what the run collects of that debt.
    Both are non-negative, net-only movements with no remittance code.
    """

    CASH_EARNINGS = "cash_earnings"
    NON_CASH_BENEFITS = "non_cash_benefits"
    EMPLOYEE_DEDUCTIONS = "employee_deductions"
    EMPLOYEE_CONTRIBUTIONS = "employee_contributions"
    EMPLOYER_CONTRIBUTIONS = "employer_contributions"
    BILATERAL_FUND_EMPLOYEE = "bilateral_fund_employee"
    BILATERAL_FUND_EMPLOYER = "bilateral_fund_employer"
    ORDINARY_TAX = "ordinary_tax"
    SUBSTITUTE_TAX = "substitute_tax"
    SEPARATE_TAX = "separate_tax"
    SURTAX = "surtax"
    CREDITS = "credits"
    CREDIT_RECOVERIES = "credit_recoveries"
    CREDIT_RECOVERY_SHORTFALL = "credit_recovery_shortfall"
    TAX_REFUNDS = "tax_refunds"
    SURTAX_REFUNDS = "surtax_refunds"
    TFR_ACCRUAL = "tfr_accrual"
    TFR_SETTLEMENT = "tfr_settlement"
    PENSION_FUND_EMPLOYEE = "pension_fund_employee"
    PENSION_FUND_EMPLOYER = "pension_fund_employer"
    PENSION_FUND_TFR = "pension_fund_tfr"
    TFR_TREASURY_FUND = "tfr_treasury_fund"
    PERSONAL_WITHHOLDINGS = "personal_withholdings"
    NET_PAY_SHORTFALL = "net_pay_shortfall"
    NET_PAY_DEBT_RECOVERY = "net_pay_debt_recovery"


class LedgerEntry(BaseModel):
    """One monetary event posted to a single logical account.

    Amounts are signed: positive values increase the account balance,
    negative values decrease it.  All amounts are in EUR.

    Attributes:
        payment_date: Calendar date on which this amount is paid to or
            withheld from the employee (typically the last day of the
            competence month).
        source_item_id: The ``item_id`` of the :class:`PayItem` that
            originated this entry, when available.
        policy_decision_id: The ``policy_id`` of the
            :class:`PolicyDecision` that governs the treatment of this
            item, when available.
        remittance_code: F24 codice tributo the amount is remitted or
            offset under, one of
            :mod:`~italian_payroll_engine.ledger.remittance.models`; ``None`` when
            the amount is not remitted by F24 or its code is not verified.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    entry_id: str
    competence_period: CompetencePeriod
    payment_date: date
    pay_item_id: str
    pay_item_kind: str
    account: AccountKind
    amount: Decimal = Field(allow_inf_nan=False)
    source_item_id: str = ""
    policy_decision_id: str | None = None
    note: str = ""
    remittance_code: str | None = None


# ---------------------------------------------------------------------------
# Accounting domain types
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PostingIntent:
    """Handler-produced posting decision before period fields are applied.

    Handlers supply identity, account routing, amount, and policy reference.
    :func:`~italian_payroll_engine.ledger.posting.services.post` adds
    ``competence_period`` and ``payment_date`` to produce a :class:`LedgerEntry`.

    Attributes:
        entry_id: Unique ledger entry identifier for this posting.
        source_item_id: The ``item_id`` of the originating :class:`PayItem`.
        pay_item_kind: Pay-item kind string, used for policy resolution lookups.
        account: Logical account this posting targets.
        amount: Monetary amount in EUR (positive increases the account balance).
        policy_decision_id: Stable policy rule identifier from the resolver.
        note: Optional free-text annotation.
        remittance_code: F24 codice tributo of the amount, when verified.
    """

    entry_id: str
    source_item_id: str
    pay_item_kind: str
    account: AccountKind
    amount: Money
    policy_decision_id: str | None = None
    note: str = ""
    remittance_code: str | None = None
