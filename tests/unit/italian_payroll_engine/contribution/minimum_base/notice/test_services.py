"""The issue of a minimum INPS base that cannot be fixed."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.contribution.minimum_base.notice.services import (
    minimum_base_issues,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.minimum_base.results import MinimumBase
    from italian_payroll_engine.period.context.services import RunContext


def test_the_issue_is_of_the_employee_contributions_and_cites_the_source() -> None:
    """An undetermined minimum blocks ``inps_employee``, with its source."""
    source = object()
    minimum = SimpleNamespace(
        undetermined=True,
        reason=MinimumBaseReason.MONTH_PAY_UNKNOWN,
        compared=Decimal(1000),
        bound=Decimal(1500),
        actual=Decimal(1000),
        above_pay=None,
        counts=(),
        source=source,
    )

    (issue,) = minimum_base_issues(
        cast("RunContext", None), cast("MinimumBase", minimum)
    )

    assert issue.capability == "inps_employee"
    assert cast("object", issue.source) is source
