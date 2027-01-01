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
    ("option", "message"),
    [
        (
            {"abolished_scheduled_only": True},
            "abolished-holiday eligibility needs abolished_festivities",
        ),
        (
            {"abolished_quadro_reduction_through": 2025},
            "abolished-holiday eligibility needs abolished_festivities",
        ),
        (
            {"bucket": "ferie"},
            "ferie are not a permit bucket: state them in LeaveRules",
        ),
        (
            {"bucket": "ex_festivita", "includes_ex_festivita": True},
            "only the rol bucket can include the ex festività hours",
        ),
        (
            {"parental_leave_unserved": True},
            "parental_leave_unserved needs a measure of the absences",
        ),
        (
            {"annual_hours": [{"hours": 40}, {"hours": 50}]},
            (
                "annual_hours needs, for each set of sub-sectors, one tier "
                "without headcount_above and distinct sizes; got [None, None]"
            ),
        ),
    ],
    ids=[
        "scheduled-only",
        "quadro-reduction",
        "ferie",
        "combined",
        "parental",
        "tiers",
    ],
)
def test_invalid_permit_options_are_rejected(
    option: dict[str, object],
    message: str,
) -> None:
    """Invalid permit clauses identify the incompatible options or tiers."""
    data: dict[str, object] = {
        "bucket": "rol",
        "annual_hours": [{"hours": 80}],
    }
    with pytest.raises(ValidationError) as error:
        PermitRules.model_validate(data | option)
    assert error.value.errors()[0]["msg"] == f"Value error, {message}"
