"""Four contractual nil-notice endings in signed Sanità texts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-aran")
_END = date(2026, 3, 31)


@pytest.mark.parametrize(
    ("cause", "contract", "page"),
    [
        (TerminationCause.FIXED_TERM_EXPIRY, FixedTerm(term_ends_on=_END), "72"),
        (
            TerminationCause.FIXED_TERM_EXPIRY,
            FixedTerm(term_ends_on=date(2026, 6, 30)),
            "72",
        ),
        (TerminationCause.MANDATORY_RETIREMENT, Permanent(), "86"),
        (TerminationCause.RECRUITMENT_REVOKED, Permanent(), "58"),
        (TerminationCause.NEW_APPOINTMENT_PROBATION_WAIVER, Permanent(), "38"),
    ],
    ids=["term", "substitute-return", "age-limit", "revocation", "waiver"],
)
def test_the_certified_ending_owes_neither_party_notice(
    cause: TerminationCause, contract: Permanent | FixedTerm, page: str
) -> None:
    """Arts. 50 c. 10, 73 c. 2, 39 c. 3 and 25 cc. 11-12, respectively.

    Fully worked March is EUR 2076.58 + 76.92 + 20.77 + 123.94 = 2298.21
    before the public TFR cut and closing accruals. Notice is EUR 0 in each
    case, not an ordinary dismissal or resignation at that monthly pay.
    """
    hired = date(2025, 6, 1) if isinstance(contract, FixedTerm) else date(2016, 1, 1)
    result = commercio_run(
        NoticeIndemnityEvent(_END),
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        contract_type=contract,
        employment_period=EmploymentPeriod(hired, _END, cause),
    )
    (decision,) = (d for d in result.decisions if d.capability == "termination_notice")
    assert decision.amount == 0
    assert decision.reason_code == "notice_not_owed_for_certified_ending"
    assert decision.source is not None
    assert decision.source.page == page
    assert sum(
        i.amount
        for i in result.pay_items
        if i.kind in {"base_salary_earning", "fixed_allowance_earning"}
    ) == Decimal("2298.21")
