(
    """Defaults of the fields of"""
    """ :class:`~italian_payroll_engine.inputs.PensionFundEnrolment`."""
)

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["PENSION_FUND_DEFAULTS"]

_REPORTED = FactEnforcement.REPORTED

#: Classification of each defaulted field of the enrolment.
PENSION_FUND_DEFAULTS: Mapping[str, FieldDefault] = {
    "PensionFundEnrolment.cash_suspended": absence_is_fact(
        "collect regular cash shares unless the fund confirms a suspension"
    ),
    "PensionFundEnrolment.paid_absence_cash_shares": absence_is_fact(
        "ordinary shares unless a qualifying paid absence carry is stated"
    ),
    "PensionFundEnrolment.tfr_share": absence_is_fact(
        "the whole TFR maturando goes to the fund"
    ),
    "PensionFundEnrolment.young_member": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund.young_member",
        _REPORTED,
        "unknown young membership: a fund with a young member rate (Cometa) "
        "uses its base rate and the run has a missing_fact young_member "
        "blocker",
    ),
    "PensionFundEnrolment.paper_enrolment": absence_is_fact(
        "No paper membership confirmed: no paper-only enrolment fee."
    ),
    "PensionFundEnrolment.enrolled_on": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund.enrolled_on",
        _REPORTED,
        "unknown day of joining: a fund with an enrolment fee (Fon.Te.) "
        "leaves the fee out and the run that would carry the fee of a worker "
        "who joined at the hiring has a missing_fact enrolled_on blocker",
    ),
    "PensionFundEnrolment.support_contract": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund.support_contract",
        _REPORTED,
        "unknown sostegno all'occupazione contract: a fund with its rate (DMO "
        "art. 70: Fon.Te. 1.05%) uses its base rate and the run has a "
        "missing_fact support_contract blocker",
    ),
    "PensionFundEnrolment.extra_deduction": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund.extra_deduction",
        _REPORTED,
        "unknown extra deduction: the ordinary cap, a missing_fact",
    ),
    "PensionFundEnrolment.conventional_base": requires_fact(
        "pension_fund_contribution",
        "employment.pension_fund.conventional_base",
        _REPORTED,
        "unknown conventional base: a fund on a conventional base "
        "(Previambiente) leaves its rates out and the run has a missing_fact "
        "conventional_base blocker",
    ),
    "PensionFundEnrolment.seniority_to_fund": absence_is_fact(
        "the conversion of the seniority increments into fund contributions "
        "is an option of the worker (Previambiente art. 65 lett. A) bis): "
        "not exercised unless stated; where the fund makes it the rule for "
        "the hirings from a day (Elettrici art. 39 c. 5: 2020), the worker did "
        "not opt for the increments"
    ),
    "PensionFundEnrolment.seniority_converted_on": absence_is_fact(
        "a new hire converts the seniority increments from the hire "
        "(Previambiente art. 65 lett. A) bis c. 1): none stays in the pay"
    ),
}
