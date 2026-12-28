"""Direct checks of mutually exclusive absence measures for permits."""

import pytest
from pydantic import ValidationError

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.leave.permit.models import PermitRules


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
        match="absences_by_day and unpaid_days_unserved are two measures: state one",
    ):
        PermitRules.model_validate(data)
