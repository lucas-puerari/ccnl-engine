"""Defaults of the parental leave facts: income and local hourly agreement."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.default.models import FactEnforcement, absence_is_fact, requires_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.default.models import FieldDefault

_INCOME = (
    "unknown individual income of the parent: a day past the indemnified months "
    "(art. 34 c. 3 D.Lgs. 151/2001) is paid nothing, with a missing_fact "
    "individual_income blocker"
)

_PROLONGED = (
    "a leave of art. 32 D.Lgs. 151/2001; when the income condition leaves days "
    "unpaid, the parental_prolongation_unstated notice names the prolongation of "
    "art. 33"
)

_AGREEMENT = (
    "unknown company or territorial agreement on the leave by the hour: the run "
    "applies the criterion of art. 32 c. 1-ter D.Lgs. 151/2001, with a "
    "missing_fact local_hourly_agreement blocker"
)

_ENTRY = (
    "a child born to the parent, whose leave is counted from the birth; an "
    "adopted or fostered child's entry into the family is a fact the event "
    "records (art. 36 D.Lgs. 151/2001)"
)

PARENTAL_DEFAULTS: Mapping[str, FieldDefault] = {
    "MaternityLeaveEvent.variable_pay": absence_is_fact(
        "no variable pay in the CCNL top-up: the fixed monthly pay"
    ),
    "PaternityLeaveEvent.multiple_birth": absence_is_fact(
        "a single birth: INPS pays ten days (art. 27-bis D.Lgs. 151/2001)"
    ),
    "PaternityLeaveEvent.days_taken_before": absence_is_fact(
        "the event holds the whole leave: its days are the first of the birth, "
        "INPS paying the first ten (twenty for a multiple birth)"
    ),
    "ParentalLeaveEvent.entered_family_on": absence_is_fact(_ENTRY),
    "HourlyParentalLeaveEvent.entered_family_on": absence_is_fact(_ENTRY),
    "ParentalLeaveEvent.individual_income": requires_fact(
        "parental_leave", "event.individual_income", FactEnforcement.REPORTED, _INCOME
    ),
    "ParentalLeaveEvent.prolonged": requires_fact(
        "parental_leave", "event.prolonged", FactEnforcement.REPORTED, _PROLONGED
    ),
    "HourlyParentalLeaveEvent.individual_income": requires_fact(
        "parental_leave", "event.individual_income", FactEnforcement.REPORTED, _INCOME
    ),
    "HourlyParentalLeaveEvent.local_hourly_agreement": requires_fact(
        "parental_leave",
        "event.local_hourly_agreement",
        FactEnforcement.REPORTED,
        _AGREEMENT,
    ),
}
