(
    """Defaults of the fields of"""
    """ :class:`~italian_payroll_engine.events.BilateralFundEvent`."""
)

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["FUND_DEFAULTS"]

#: Classification of each defaulted field of a bilateral fund event.
FUND_DEFAULTS: Mapping[str, FieldDefault] = {
    "BilateralFundEvent.in_cassa_edile_share": absence_is_fact(
        "a sum paid to the Cassa Edile, in its 15% of the INPS base; the quote "
        "di adesione contrattuale and a line the Cassa leaves out of its list "
        "are stated apart"
    ),
    "BilateralFundEvent.employer_amount_taxable": absence_is_fact(
        "a contribution of the employer that is no income of the worker; that of a "
        "provincial Cassa extra legem of the operai agricoli is (Allegato 7)"
    ),
    "BilateralFundEvent.lost_wages": absence_is_fact(
        "a contribution stated in euro and not worked out on the pay lost during a "
        "suspension of the solidarity fund (ABI art. 6)"
    ),
    "BilateralFundEvent.fund": absence_is_fact(
        "a contribution of a fund the run does not pay; when the run pays funds "
        "too, a notice names them, and a quota di adesione contrattuale without "
        "its code is refused where the run withholds one"
    ),
}
