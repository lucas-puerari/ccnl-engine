"""The permits of art. 111 do not accrue on a Turismo rest extension.

Art. 114 bis c. 5 (renewal of 18 January 2014, pp. 15-16) counts the
extension "ai soli fini del calcolo dei ratei di ferie, tredicesima e
quattordicesima mensilità, con esclusione [...] di ogni altro istituto".
A level 4 seasonal term to 30 September 2026, extended to Saturday 3
October: the October run accrues 3/26 of a twelfth of the 26 ferie days,
0.25 days at 1,695.69 / 26 = EUR 16.30, and no hour of the 104 of permits
(3/26 of 104 / 12 = 1 h, EUR 9.86, without the clause).  On a contract
that ends at its term the same October days would not exist; a permanent
worker's October accrues the permits as always.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import AbsenceEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)


def _run(term: date, end: date, events: tuple[AbsenceEvent, ...] = ()) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 10),
            payment_date=date(2026, 10, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=NaspiExclusion.SEASONAL,
                    term_ends_on=term,
                ),
                employment_period=EmploymentPeriod(
                    _HIRED, end, TerminationCause.MUTUAL_AGREEMENT
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _leave(result: PeriodResult) -> dict[str, tuple[Decimal, Decimal]]:
    return {
        i.item_id.split("_")[1]: (i.quantity, i.amount)
        for i in result.pay_items
        if i.kind == "leave_settlement_item"
    }


def test_the_extension_accrues_the_ferie_and_no_permit() -> None:
    """0.25 days of ferie, no hour of permits, and no issue of the accrual."""
    result = _run(date(2026, 9, 30), date(2026, 10, 3))
    assert _leave(result) == {"ferie": (Decimal("0.25"), Decimal("16.30"))}
    assert not [i for i in result.issues if "accru" in i.code]


def test_the_days_to_the_term_accrue_the_permits() -> None:
    """Term 2 October, end 3 October: 2 days accrue permits, 3 the ferie.

    Permits 104 x 2/26 / 12 = 0.6667 h at 1,695.69 / 172 = 6.57; ferie
    26 x 3/26 / 12 = 0.25 days, 16.30.
    """
    result = _run(date(2026, 10, 2), date(2026, 10, 3))
    leave = _leave(result)
    assert leave["ferie"] == (Decimal("0.25"), Decimal("16.30"))
    assert round(leave["rol"][0], 4) == Decimal("0.6667")
    assert leave["rol"][1] == Decimal("6.57")
    reasons = {d.reason_code for d in result.decisions}
    assert "residual_leave_estimated" not in reasons


def test_a_suspended_day_before_the_term_accrues_no_permit() -> None:
    """Term 2 October, 1 October suspended: 1 day of permits, 2 of ferie.

    Permits 104 x 1/26 / 12 = 0.3333 h, 3.29; ferie 26 x 2/26 / 12 =
    0.1667 days, 10.87.
    """
    absence = AbsenceEvent(
        date(2026, 10, 1),
        Decimal(8),
        no_pay_due=True,
        suspends_accrual=True,
        working_days=1,
    )
    result = _run(date(2026, 10, 2), date(2026, 10, 3), (absence,))
    leave = _leave(result)
    assert round(leave["rol"][0], 4) == Decimal("0.3333")
    assert round(leave["ferie"][0], 4) == Decimal("0.1667")
    reasons = {d.reason_code for d in result.decisions}
    assert "residual_leave_estimated" not in reasons
