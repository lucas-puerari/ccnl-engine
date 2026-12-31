"""Terziario Confesercenti, text of 27 February 2026: arts. 4, 170, 172, 226, 246.

Art. 226 (p. 154): the employer that pays the premium of the guarantee policy
may take it back "rivalendosi sulla retribuzione del prestatore d'opera".

Art. 172 (p. 125), an unpaid leave: "non ha diritto alla retribuzione"; so are
those of arts. 31, 170 c. 3, 179, 196, 198, 203 and 205.  Its working days are
deducted at the daily quota (art. 214, one 26th).

Art. 170 (p. 124): the days at a polling station are "a tutti gli effetti,
giorni di attività lavorativa"; one of rest is paid one more daily quota.

Art. 246 (p. 161): "al prestatore che recede per giusta causa compete
l'indennità di cui al successivo art. 252".

Art. 4 (pp. 17-18): the indennità di vacanza contrattuale is due six months
after the expiry of 31 March 2027, so the runs from 1 October 2027 say so.

Level IV hired in 2020, 1,823.00 a month in March 2026: 1,257.46 + 524.22 +
41.32 of two scatti.  A day is 70.12.  The notice of a resignation for just
cause is the one of a dismissal, 30 days: 1,823.00 x 14 / 12 = 2,126.83.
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
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.events import AbsenceEvent, PollingDutyEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"


def test_the_premium_of_the_policy_is_taken_from_the_net() -> None:
    """60.00 less in the net, nothing changed in the gross and the bases."""
    premium = PersonalWithholding(
        "policy",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(60),
        Decimal(60),
    )
    plain = commercio_run(ccnl_id=_CCNL, level_code="IV")
    held = commercio_run(
        ccnl_id=_CCNL, level_code="IV", personal_withholdings=(premium,)
    )

    assert held.period_net == plain.period_net - 60
    assert held.period_gross == plain.period_gross


def test_the_days_of_an_aspettativa_are_not_paid() -> None:
    """Five working days from Monday 2 March: 5 x 1,823.00 / 26."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(40),
            end_date=date(2026, 3, 6),
            working_days=5,
            no_pay_due=True,
            suspends_accrual=True,
        ),
        ccnl_id=_CCNL,
        level_code="IV",
    )

    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("350.58")
    ]


def test_the_days_of_rest_at_a_polling_station() -> None:
    """Saturday 21 and Sunday 22 March, days of rest: two quotas of 70.12."""
    days = (date(2026, 3, 21), date(2026, 3, 22))
    result = commercio_run(
        PollingDutyEvent(days, compensatory_rest=False),
        ccnl_id=_CCNL,
        level_code="IV",
    )

    assert result.period_gross == Decimal("1823.00") + Decimal("140.23")


def test_a_resignation_for_just_cause_is_paid_the_notice() -> None:
    """The 30 days of art. 251 with the ratei of the 13th and the 14th."""
    worker = Leaver(_CCNL, "IV", date(2020, 1, 1), WorkerCategory.IMPIEGATO)
    result = terminate(
        worker, date(2026, 3, 31), TerminationCause.RESIGNATION, just_cause=True
    )

    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal("2126.83")]


@pytest.mark.parametrize(("month", "marked"), [(9, False), (10, True)])
def test_the_vacancy_allowance_is_marked_from_october_2027(
    month: int, *, marked: bool
) -> None:
    """The limitation of art. 4 is in the runs from 1 October 2027 only."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="IV",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )

    assert ("vacancy_allowance_2027" in repr(result)) is marked
