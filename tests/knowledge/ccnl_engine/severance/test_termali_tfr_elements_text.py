"""Terme Federterme art. 43 II: the elements of the TFR.

CCNL of 8 October 2024 (PDF p. 51): the pay for the TFR "è costituita [...]
esclusivamente dai seguenti elementi: minimo tabellare; indennità di
contingenza [...]; eventuali aumenti periodici di anzianità; [...] tredicesima
e quattordicesima mensilità; [...] maggiorazione per lavoro di 8 ore
continuative di cui all'art. 25 [...]".

Level 3 in March 2026: 1,681.94, the EDR of 10.32 out: 1,671.62 / 13.5 =
123.82, less the 0.50% of L. 297/1982 on the whole pay, 8.41: 115.41.  The
6.5% of a day of 8 continuous hours, 5.05, adds 0.37 to the quota and 0.02 to
that 0.50%.  The other premiums add to the 0.50% alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from ccnl_engine.events import NightShiftEvent, OvertimeEvent, ShiftWorkEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from ccnl_engine.working_time.inputs import ShiftKind
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import EMPLOYER, ENGINE
from tests.knowledge.ccnl_engine.termination.builders import (
    Leaver,
    terminate,
    tfr_quota,
)

if TYPE_CHECKING:
    from ccnl_engine.events import WorkEvent

pytestmark = pytest.mark.census("aziende-termali-federterme")

_ID = "aziende-termali-federterme"
_DAY, _HOURS = date(2026, 3, 11), Decimal(8)
_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize(
    ("events", "gross", "quota"),
    [
        ((), "1681.94", "115.41"),
        (
            (ShiftWorkEvent(_DAY, hours=_HOURS, kind=ShiftKind.DAY),),
            "1686.99",
            "115.76",
        ),
        ((NightShiftEvent(_DAY, hours=_HOURS, regular=True),), "1720.52", "115.21"),
        ((OvertimeEvent(_DAY, Decimal(2), non_occasional=True),), "1709.06", "115.27"),
    ],
    ids=["month", "continuous-hours", "night", "overtime"],
)
def test_the_tfr_takes_the_listed_elements(
    events: tuple[WorkEvent, ...], gross: str, quota: str
) -> None:
    """The month alone, and with one premium each; regular work changes nothing."""
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )
    notices = {issue.code for issue in result.issues}

    assert result.period_gross == Decimal(gross)
    assert tfr_quota(result) == Decimal(quota)
    assert not notices & {"supplement_tfr_not_read", "supplement_regularity_unstated"}


def test_the_end_leaves_the_ferie_out() -> None:
    """2 to 18 March, level 5, in probation: the ratei in, the ferie out.

    18 / 30 of the month 878.48, ratei 122.01 and 121.15, a twelfth of the
    ferie 13.33 hours x 8.446951 = 112.63, 1,234.27 in all.  The ferie and
    the EDR of the month, 6.19, stay out; the thirteenth is listed whole:
    1,115.45 / 13.5 = 82.63, less the 0.50% of L. 297/1982, 6.17.
    """
    result = terminate(
        Leaver(_ID, "5", date(2026, 3, 2), WorkerCategory.IMPIEGATO),
        date(2026, 3, 18),
        TerminationCause.RESIGNATION,
        probation_until=date(2026, 3, 25),
    )

    assert result.period_gross == Decimal("1234.27")
    assert tfr_quota(result) == Decimal("76.46")
