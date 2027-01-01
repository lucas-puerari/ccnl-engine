"""The service of the notice after a change of contractor.

Ristorazione collettiva arts. 229 c. 1 and 230 c. 2 (CCNL of 8 February 2018):
the employment with the new contractor starts "ex novo" and the service with
the outgoing one counts "ai soli fini del computo di cui all'articolo 182".
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.service.rules import own_service

_HIRED = date(2025, 9, 1)
_DAY = date(2026, 8, 31)
_OLD = SeniorityFact(151, date(2025, 4, 1), SenioritySource.PAYSLIP)


@pytest.mark.parametrize(
    ("from_hire", "hired_on", "months"),
    [(True, _HIRED, 11), (False, _HIRED, 167), (True, None, 167)],
    ids=["own-employment", "recognised-service", "hire-unknown"],
)
def test_the_old_service_is_left_out_of_the_notice(
    from_hire: bool, hired_on: date | None, months: int
) -> None:
    """Eleven months with the new contractor, 167 with the old service."""
    work = load_ccnl("pubblici-esercizi-fipe-angem-ristorazione-collettiva").work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(update={"service_from_hire": from_hire})

    counted = own_service(rules, _OLD, hired_on, _DAY)

    assert counted.months_at(_DAY) == months
    assert counted.source is SenioritySource.PAYSLIP


def test_a_shorter_recognised_service_is_kept() -> None:
    """Months the employer does not recognise are not given back by the hire."""
    work = load_ccnl("pubblici-esercizi-fipe-angem-ristorazione-collettiva").work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(update={"service_from_hire": True})
    short = SeniorityFact.since(date(2026, 3, 1), SenioritySource.PAYSLIP)

    assert own_service(rules, short, _HIRED, _DAY) is short
