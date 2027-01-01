"""The notice of a dismissal by its ground: ABI allegato 6, Federcasse art. 84.

ABI signed coordinated text, PDF p. 302-304, annex 6: art. 86(a) with
maximum improved pension pays third-area workers "2 mesi"; art. 86(b)
without improved pension pays third-area workers "3 mensilità" from five
to ten years. Art. 86(c) pays 3 monthly pays up to five years, 4 up to ten.

Federcasse 3AP2 after 17 years: 7 months for justified reason, 8 for lasting
invalidity.  Quadri: 5 months up to six years, half a month more for each
further completed year, 10 at most.  1a area invalidity: a quarter month per
completed year, at least 1 and at most 4: six years pay 1.5 months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

_D = TerminationCause.DISMISSAL
_JUSTIFIED = DismissalGround.JUSTIFIED_REASON


def _run(ground: DismissalGround | None) -> tuple[set[str], list[Decimal | str | None]]:
    hired, ended = date(2020, 1, 1), date(2026, 1, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=ended,
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    ended_by=_D,
                    just_cause=False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )
    months = [
        d.inputs.get("indemnity_months")
        for d in result.decisions
        if d.reason_code == "notice_indemnity_due"
    ]
    return {i.code for i in result.issues}, months


def test_without_the_ground_the_fact_is_missing() -> None:
    """ABI sets the notice by the ground: unstated, it is a missing fact."""
    codes, months = _run(None)

    assert "notice_dismissal_ground_unknown" in codes
    assert months == []


def test_a_justified_reason_after_six_years_pays_four_months() -> None:
    """Six years of service: the 5-10 band, 4 monthly pays."""
    codes, months = _run(_JUSTIFIED)

    assert "notice_dismissal_ground_unknown" not in codes
    assert months == [Decimal(4)]
