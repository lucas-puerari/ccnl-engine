"""2008 arts. 38(3), 42(3), PDF pp. 29, 32: no substitute notice.

Automatic age-limit retirement owes neither notice nor its indemnity; failure
to return from unpaid leave also carries no substitute notice indemnity.
A termination without a notice event must therefore generate no notice pay.
"""

from datetime import date

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_ended_employment_without_notice_event_pays_no_notice() -> None:
    """The university reports the exempt exit without a notice event."""
    result = commercio_run(
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 2, 25), date(2026, 3, 31)),
    )
    assert not [item for item in result.pay_items if "notice" in item.item_id]
    assert not [d for d in result.decisions if "notice" in d.capability]
