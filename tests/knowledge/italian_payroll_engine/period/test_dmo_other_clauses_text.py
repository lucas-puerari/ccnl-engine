"""DMO arts. 142, 150, 158, 206 and 226: days and sums outside the table.

Testo Unico of 29 September 2025 (PDF pages).  Art. 206 (p. 60): the employer that
pays the premium of the guarantee policy may take it back "rivalendosi sulla
retribuzione del prestatore d'opera"; art. 214 (p. 61) lets it take back a lost
uniform. Art. 158 (p. 49), an unpaid leave, "aspettativa non retribuita"; so are
those of arts. 27, 150 c. 3, 155, 175 and 177.  Its working days are deducted at the
daily quota (art. 193, one 26th). Art. 150 (p. 46): the days at a polling station
are "a tutti gli effetti, giorni di attività lavorativa"; one of rest is paid one
more daily quota. Art. 226 (p. 63): the worker who leaves for just cause has the
indemnity of art. 232.

Level IV hired in 2020, 1,823.00 a month in March 2026: 1,257.46 + 524.22 + 41.32 of
two scatti.  A day is 70.12.  The notice of a resignation for just cause is the one
of a dismissal, 30 days: 1,823.00 x 14 / 12 = 2,126.83.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.events import AbsenceEvent, PollingDutyEvent
from italian_payroll_engine.inputs import (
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

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"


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
    """The 30 days of art. 231 with the ratei of the 13th and the 14th."""
    worker = Leaver(_CCNL, "IV", date(2020, 1, 1), WorkerCategory.IMPIEGATO)
    result = terminate(
        worker, date(2026, 3, 31), TerminationCause.RESIGNATION, just_cause=True
    )

    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal("2126.83")]
