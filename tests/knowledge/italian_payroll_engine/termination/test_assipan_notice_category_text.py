"""Assipan art. 54 (PDF p. 66): the notice by category, at every level.

"di 30 giorni di calendario per il personale impiegatizio e di 15 giorni di
calendario per il restante personale".  Art. 23 (pp. 38-39) has clerical
jobs at the levels below II too: IIIB "aiuto contabile", IV "attività
amministrativa d'ufficio", V "dattilografo", beside the manual ones.

Level IV dismissed on 31 March 2026 with no notice worked: 1,743.76 and the
premium of 23.55, over 14 payments, are 1,767.31 x 14 / 12 = 2,061.86 a month:
2,061.86 for the 30 days of an impiegato, 1,030.93 for the 15 of an operaio.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("panificazione-assipan")


_HIRED, _ENDED = date(2025, 1, 1), date(2026, 3, 31)


@pytest.mark.parametrize(
    ("category", "days"),
    [(WorkerCategory.IMPIEGATO, 30), (WorkerCategory.OPERAIO, 15)],
    ids=["impiegati", "operai"],
)
def test_the_notice_goes_by_category_at_every_level(
    category: WorkerCategory, days: int
) -> None:
    """Thirty days for an impiegato and fifteen for an operaio, I to VI."""
    ccnl = load_ccnl("panificazione-assipan")
    assert ccnl.work_rules is not None
    notice = ccnl.work_rules.notice
    assert notice is not None

    got = {}
    for level in ccnl.levels:
        for cause in (TerminationCause.DISMISSAL, TerminationCause.RESIGNATION):
            for months in (0, 60, 240):
                band = notice.band(level.code, cause, months, category)
                assert band is not None
                got[level.code, cause, months] = (
                    band.months,
                    band.days,
                    band.working_days,
                )

    assert len(got) == 7 * 2 * 3
    assert set(got.values()) == {(0, days, False)}


@pytest.mark.parametrize(
    ("category", "amount"),
    [
        (WorkerCategory.IMPIEGATO, Decimal("2061.86")),
        (WorkerCategory.OPERAIO, Decimal("1030.93")),
        (None, None),
    ],
    ids=["impiegato", "operaio", "not-stated"],
)
def test_the_indemnity_of_a_level_iv_worker(
    category: WorkerCategory | None, amount: Decimal | None
) -> None:
    """The category is the caller's: without it the notice is not computed."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id="panificazione-assipan",
                level_code="IV",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, _ENDED, TerminationCause.DISMISSAL, False
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )

    due = [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    unknown = "notice_category_unknown" in {i.code for i in result.issues}
    assert [d.amount for d in due] == ([] if amount is None else [amount])
    assert unknown is (amount is None)
