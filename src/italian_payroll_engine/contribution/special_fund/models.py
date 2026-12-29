"""Special pension fund of INPS that replaces the IVS of the FPLD for a CCNL.

The staff of some employers is enrolled in a pension fund of INPS other
than the Fondo pensioni lavoratori dipendenti: the Fondo di quiescenza ex
IPOST of Poste Italiane (INPS circ. 35/2011), funded at the IVS rates of
L. 662/1996 art. 1 c. 240 and L. 296/2006 art. 1 c. 769 and on the base of
the State staff (D.L. 487/1993 art. 6 c. 7).  The fund belongs to the CCNL:
the employer keeps the minor contributions of its INPS sector, with these
changes:

- the IVS rates of the fund replace those of the sector;
- ``excluded_employer_rate`` is a minor contribution the employer does not
  owe (the CUAF of Poste Italiane S.p.A., L. 449/1997 art. 53 c. 8);
- the additional IVS of the FPLD that L. 297/1982 art. 3 c. 15 levies on
  the general insurance, and c. 16 deducts from the TFR, is not owed
  (``tfr_ivs_deduction`` false);
- ``credit_employee_rate`` is the worker contribution to the Gestione fondo
  credito on the pension base (L. 662/1996 art. 1 cc. 242 and 246);
- ``assistance`` is a worker contribution on a share of the fixed pay net
  of the pension withholding (L. 208/1952 art. 3 c. 3);
- ``fixed_pay_uplift`` raises the fixed monthly pay by a share, for the IVS
  and the credit only, less the accessory pay of the month (L. 724/1994
  art. 15 c. 1, L. 335/1995 art. 2 c. 10: the competenze accessorie are
  contributory only past the 18% of the fixed pay), the allowances of
  ``uplift_excluded`` left out of the raised pay (the indennità integrativa
  speciale, which the same article excludes).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import NonNegativeRate

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates
    from italian_payroll_engine.sector.models import YearRules

__all__ = ["FundAssistance", "SpecialPensionFund", "with_special_fund"]


class FundAssistance(BaseModel):
    """Worker contribution on a share of the fixed pay, net of the IVS.

    Attributes:
        employee_rate: Rate of the worker.
        base_share: Share of the fixed monthly pay, net of the worker's
            pension withholding on it, that forms the base.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    employee_rate: NonNegativeRate
    base_share: NonNegativeRate


class SpecialPensionFund(BaseModel):
    """IVS and fund contributions of a special pension fund of INPS.

    Attributes:
        code: Short name of the fund.
        employer_ivs_rate: IVS rate of the employer.
        employee_ivs_rate: IVS rate of the worker.
        excluded_employer_rate: Minor contribution of the sector rates the
            employer does not owe, taken off every employer rate.
        tfr_ivs_deduction: Whether the additional IVS of L. 297/1982 is
            deducted from the TFR.
        credit_employee_rate: Worker rate of the credit contribution on the
            pension base, ``None`` when none is owed.
        assistance: Worker contribution on the fixed pay, ``None`` when none
            is owed.
        fixed_pay_uplift: Share the fixed monthly pay is raised by for the
            IVS, less the accessory pay; ``None`` for no uplift.
        uplift_excluded: Codes of the allowances of the pay chain the uplift
            leaves out (the IIS of L. 724/1994 art. 15 c. 1).
        provenance: Source of the rates.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    employer_ivs_rate: NonNegativeRate
    employee_ivs_rate: NonNegativeRate
    excluded_employer_rate: NonNegativeRate
    tfr_ivs_deduction: bool
    credit_employee_rate: NonNegativeRate | None = None
    assistance: FundAssistance | None = None
    fixed_pay_uplift: NonNegativeRate | None = None
    uplift_excluded: tuple[str, ...] = ()
    provenance: RuleProvenance


def _fund_rates(inps: InpsRates, fund: SpecialPensionFund) -> InpsRates:
    """Return ``inps`` with the IVS of ``fund`` and without its excluded rate.

    Returns:
        The rates moved by the IVS difference and the excluded rate, every
        employer rate by category alike, with the credit rate of the fund.
    """
    from italian_payroll_engine.contribution.rate.models import PublicCreditRate  # noqa: PLC0415

    employee = fund.employee_ivs_rate - inps.employee_ivs_rate
    employer = fund.employer_ivs_rate - inps.employer_ivs_rate
    employer -= fund.excluded_employer_rate
    credit = fund.credit_employee_rate
    return inps.model_copy(
        update={
            "employee_rate": inps.employee_rate + employee,
            "employee_ivs_rate": fund.employee_ivs_rate,
            "employer_rate": inps.employer_rate + employer,
            "employer_ivs_rate": fund.employer_ivs_rate,
            "employer_rate_by_category": {
                category: rate + employer
                for category, rate in inps.employer_rate_by_category.items()
            },
            "employer_fixed_term_rate_by_category": {
                category: rate + employer
                for category, rate in inps.employer_fixed_term_rate_by_category.items()
            },
            "public_credit": None
            if credit is None
            else PublicCreditRate(employee_rate=credit, provenance=fund.provenance),
        }
    )


def with_special_fund(rules: YearRules, fund: SpecialPensionFund | None) -> YearRules:
    """Return ``rules`` with the rates of the special pension fund of the CCNL.

    The apprentice rates stay those of the sector: the reduced rates of
    L. 296/2006 art. 1 c. 773 hold for every apprentice.

    Returns:
        ``rules`` unchanged without a fund or INPS rates; else the INPS
        rates of the fund and, when the fund owes no additional IVS of the
        FPLD, a TFR without its deduction.
    """
    if fund is None or rules.inps is None:
        return rules
    tfr = rules.tfr
    if not fund.tfr_ivs_deduction:
        tfr = tfr.model_copy(update={"additional_ivs": None})
    return rules.model_copy(update={"inps": _fund_rates(rules.inps, fund), "tfr": tfr})
