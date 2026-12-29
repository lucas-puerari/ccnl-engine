"""Direct checks of the options of a permit clause that exclude each other."""

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.permit.models import PermitRules


def test_two_absence_measures_are_rejected() -> None:
    """The by-day and unpaid-days measures cannot both reduce a bucket."""
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    (permit,) = work.leave_rules.permits
    data = permit.model_dump()
    data.update(absences_by_day=True, unpaid_days_unserved=True)
    with pytest.raises(
        ValidationError,
        match="worked_days_only are different measures: state one",
    ):
        PermitRules.model_validate(data)


@pytest.mark.parametrize(
    "option",
    [{"abolished_scheduled_only": True}, {"abolished_quadro_reduction_through": 2025}],
    ids=["scheduled-only", "quadro-reduction"],
)
def test_the_options_of_the_abolished_holidays_need_them(
    option: dict[str, object],
) -> None:
    """A clause without abolished holidays cannot say who is owed them."""
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    (permit,) = work.leave_rules.permits
    data = permit.model_dump() | {"abolished_festivities": False} | option
    with pytest.raises(
        ValidationError,
        match="abolished-holiday eligibility needs abolished_festivities",
    ):
        PermitRules.model_validate(data)
