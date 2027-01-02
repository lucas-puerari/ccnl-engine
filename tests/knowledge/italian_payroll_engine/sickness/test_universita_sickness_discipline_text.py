"""University staff: amounts from the signed agreement, worked out by hand.

CCNL 16 October 2008, pp. 16, 28-29, 32, 34-36; CCNL 18 January
2024, pp. 32-35 and 110. The March 2026 Collaboratore receives tabular
1,949.99 plus Ateneo allowance 182.26 = 2,132.25 per month. Article 83
(p. 60) calls Ateneo an accessory allowance, outside the fundamental pay.
Article 35 pays 270 days whole, 90 at 90%, 180 at 50%; under art. 35(15)
and CCNL 2000 art. 34(8)(a) the fixed Ateneo is included after day 10.
Art. 43 gives three months' notice after eight years, including incapacity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    NoticeIndemnityEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    march_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")

_ID = "universita-aran"
_LEVEL = "COLLABORATORE"
_CATEGORY = WorkerCategory.IMPIEGATO


def _run(*events: WorkEvent, period: EmploymentPeriod | None = None) -> PeriodResult:
    return march_run(_ID, _LEVEL, _CATEGORY, *events, period=period)


def _item(result: PeriodResult, suffix: str) -> Decimal:
    return next(i.amount for i in result.pay_items if i.item_id.endswith(suffix))


def test_fine_and_disciplinary_suspension_are_caller_imposed() -> None:
    """2024 arts. 24-25 pp. 32-35: four tabular hours = 1,949.99 / 156 * 4 = 50.

    The authority chooses the fine; five days of unpaid suspension with
    hourly_rate 1/30 of monthly pay, stated by the caller, cost 355.38.
    """
    fine = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(50)))
    assert _item(fine, "disciplinary_fine_2026-03-regular") == Decimal(50)
    # The fine is separate from wages: 2,132.25 * 80% * 2.5% rounds to 42.65.
    assert fine.period_gross == Decimal("2132.25") - Decimal("42.65")

    suspension = _run(
        AbsenceEvent(
            date(2026, 3, 2),
            Decimal(5),
            hourly_rate=Decimal("71.075"),
            end_date=date(2026, 3, 6),
            no_pay_due=True,
            suspends_accrual=True,
            reason="disciplinary_suspension",
        )
    )
    assert suspension.unpaid_absence_deduction == Decimal("355.38")


@pytest.mark.parametrize(
    ("stated", "withheld"), [("54.67", "54.67"), ("54.68", "54.67")]
)
def test_fine_stops_at_four_hours_of_pay(stated: str, withheld: str) -> None:
    """2024 art. 24(1)(c), p. 32: €2,132.25 / 156 * 4 = €54.67."""
    result = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(stated)))
    assert _item(result, "disciplinary_fine_2026-03-regular") == Decimal(withheld)
    assert any(i.code == "disciplinary_fine_above_cap" for i in result.issues) is (
        stated != withheld
    )


def test_full_sick_pay_during_probation_and_reduced_bands() -> None:
    """Art. 20 c. 5 p. 17 and 2024 art. 94 c. 5 p. 110 pay sickness normally.

    The full virtual base gives 2,132.25 x .80 x .025 = 42.65.
    Paid gross in probation is 2,132.25 - 355.38 + 325.00 - 42.65 = 2,059.22.

    For 5 days, 2,132.25 / 30 * 5 = 355.38 is taken away and tabular
    1,949.99 / 30 * 5 = 325.00 is restored; the first ten days lose the
    accessory part under art. 71 of D.L. 112/2008.
    A sickness starting 5 June 2025 reaches day 270 on 1 March 2026:
    March's share is 90% x 2,132.25 plus 10% x 2,132.25 / 30 = 1,926.13.
    One day earlier starts the 90% band on 1 March: 1,919.03.
    Starting 4 April 2025 crosses into 50% for the last day of March:
    1,919.03 less 40% of 2,132.25 / 30 = 1,890.59.
    By 7 October 2024 the whole month is at 50%: 1,066.13.
    """
    short = commercio_run(
        SicknessEpisode("probation", date(2026, 3, 2), date(2026, 3, 6)),
        ccnl_id=_ID,
        level_code=_LEVEL,
        category=_CATEGORY,
        employment_period=EmploymentPeriod(date(2026, 2, 1)),
    )
    assert _item(short, "_evt0_crnz") == Decimal(195)
    assert _item(short, "_evt0_intg") == Decimal(130)
    assert short.period_gross - short.unpaid_absence_deduction == Decimal("2059.22")

    boundary = _run(SicknessEpisode("long", date(2025, 6, 5), date(2026, 3, 31)))
    reduced = _run(SicknessEpisode("long", date(2025, 6, 4), date(2026, 3, 31)))
    assert _item(boundary, "_evt0_intg") == Decimal("1926.13")
    assert _item(reduced, "_evt0_intg") == Decimal("1919.03")
    half_boundary = _run(SicknessEpisode("long", date(2025, 4, 4), date(2026, 3, 31)))
    half_month = _run(SicknessEpisode("long", date(2024, 10, 7), date(2026, 3, 31)))
    assert _item(half_boundary, "_evt0_intg") == Decimal("1890.59")
    assert _item(half_month, "_evt0_intg") == Decimal("1066.13")


def test_grave_extended_absence_is_unpaid() -> None:
    """Art. 35 c. 2 p. 28: the approved 18 extra months have no wages.

    The caller states the approved absence and daily 1/30 of 2,132.25;
    one day takes 71.08, rather than a 50% sickness integration.
    """
    unpaid = AbsenceEvent(
        date(2026, 3, 2),
        Decimal(1),
        hourly_rate=Decimal("71.075"),
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = _run(unpaid)
    assert result.unpaid_absence_deduction == Decimal("71.08")
    # The common pay due is 2,132.25 - 71.08 = 2,061.17 in this month.
    # 2,061.17 * 80% * 2.5% rounds to 41.22 off the period gross.
    assert result.period_gross == Decimal("2132.25") - Decimal("41.22")


def test_incapacity_termination_pays_notice() -> None:
    """Art. 35 c. 4 p. 28 and art. 43 p. 32: 8 years = 3 months.

    Three times (2,132.25 plus tabular thirteenth rateo 1,949.99 / 12)
    = 6,884.25 for notice not worked; the incapacity is the caller's reason.
    """
    ended = EmploymentPeriod(
        date(2018, 1, 1),
        date(2026, 3, 31),
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
    )
    result = _run(NoticeIndemnityEvent(date(2026, 3, 31)), period=ended)
    assert _item(result, "_evt0") == Decimal("6884.25")
