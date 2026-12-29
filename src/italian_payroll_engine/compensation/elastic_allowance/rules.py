"""The allowance a part-timer agrees in place of the premiums of the clauses.

With ``Employment.elastic_clause_allowance`` stated, the run pays a twelfth
of the yearly amount every month, in full whatever the part-time hours and
not on the extra months ("da corrispondere per quote mensili"), out of the
hourly base (it is not among the elements of the retribuzione, as the
premiums it replaces are not: art. 76 c. 1) but in the TFR base, which the
CCNL does not exclude it from (art. 2120 c. 2 c.c.), and the bands of the
clauses take the rates the CCNL gives them without the premium
the allowance replaces (``time_supplements.elastic_allowance``).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.models import OvertimeBand

__all__ = ["ALLOWANCE_CODE", "with_elastic_allowance"]

#: Code of the monthly quota of the allowance on the payslip.
ALLOWANCE_CODE = "indennita_clausole_elastiche"
_FIELD = "Employment.elastic_clause_allowance"
_FEATURE = "overtime"
_MONTHS = 12


def with_elastic_allowance(ccnl: CCNL, yearly: Decimal | None) -> CCNL:
    """Return ``ccnl`` with the allowance agreed in place of the premiums.

    Returns:
        ``ccnl`` unchanged when no allowance is stated; else a copy whose
        levels pay its monthly quota and whose clause bands take the rates
        of the CCNL rule.

    Raises:
        InvalidInputError: When the CCNL has no such allowance, or the
            amount is below its minimum.
    """
    if yearly is None:
        return ccnl
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    rule = None if supplements is None else supplements.elastic_allowance
    if rules is None or supplements is None or rule is None:
        msg = f"{ccnl.meta.ccnl_id} has no allowance in place of the clause premiums"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    if yearly < rule.minimum_yearly:
        msg = f"the allowance is at least {rule.minimum_yearly} EUR a year"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    line = Allowance(
        code=ALLOWANCE_CODE,
        description="allowance in place of the premiums of the elastic clauses",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=yearly / _MONTHS
                ),
            )
        ),
        months_per_year=_MONTHS,
        tfr_relevant=rule.tfr_relevant,
        apprenticeship_pct_relevant=False,
        part_time_proportionable=False,
        provenance=rule.provenance,
    )
    levels = tuple(
        lv.model_copy(update={"fixed_allowances": (*lv.fixed_allowances, line)})
        for lv in ccnl.levels
    )
    bands = tuple(_rated(b, rule.band_rates) for b in supplements.overtime_bands)
    excluded = (*supplements.hourly_base_excluded, ALLOWANCE_CODE)
    supplements = supplements.model_copy(
        update={"overtime_bands": bands, "hourly_base_excluded": excluded}
    )
    rules = rules.model_copy(update={"time_supplements": supplements})
    return ccnl.model_copy(update={"levels": levels, "work_rules": rules})


def _rated(band: OvertimeBand, rates: dict[str, Decimal]) -> OvertimeBand:
    rate = rates.get(band.code)
    if rate is None:
        return band
    series = TimeSeries(
        periods=(ValidityPeriod(valid_from=date.min, valid_until=None, value=rate),)
    )
    return band.model_copy(update={"rate": series})
