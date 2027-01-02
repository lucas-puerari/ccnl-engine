"""Thirteenth of the public sector on reduced pay and after a dismissal.

- Public health 2022-2024 art. 60 cc. 4-6, p. 88, and art. 44 c. 2, p. 64.
- Local authorities 2019-2021 art. 75(7) and (9), p. 96; 2022-2024 art. 35(2-bis),
  p. 49; 2025-2027 art. 29(2-bis), p. 37.
- Ministries c84769 art. 72(5)-(8), p. 87; c246097 joint declaration 2, p. 37.
- Health managers 2019-2021 art. 67 cc. 4-6, pp. 101-102.

"il rateo della tredicesima mensilità, relativo ai medesimi periodi, è ridotto nella
stessa proporzione della riduzione del trattamento economico".
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.reduced_pay.services import reduced_shares
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_HEALTH = "dirigenza-sanitaria-area-sanita-aran"
_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_LEVELS = {
    "sanita-aran": "PROFESSIONISTI",
    "funzioni-locali-aran": "ISTRUTTORI",
    "funzioni-centrali-aran": "ASSISTENTI",
    _HEALTH: "DIRIGENTE",
    _MEDICAL: "DIRIGENTE",
}
_EACH = [pytest.param(n, marks=pytest.mark.census(n), id=n) for n in _LEVELS]

_SUSPENSION = AbsenceEvent(
    date(2026, 3, 1),
    hours=Decimal(160),
    end_date=date(2026, 3, 31),
    reason="criminal_case_suspension",
    suspends_accrual=False,
)
_PARENTAL = ParentalLeaveEvent(
    date(2026, 3, 1),
    date(2026, 3, 31),
    date(2025, 9, 1),
    ParentalLeaveTaken(0, 0, 0),
    protection_ended_on=date(2025, 12, 1),
    topped_up_days_before=90,
)


def _year(agreement: str, event: WorkEvent) -> Decimal:
    """Accrue the thirteenth of 2026 with one event in the year.

    Returns:
        The share of a monthly pay.
    """
    paid_on = date(2026, 12, 15)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 12),
        payment_date=paid_on,
        ccnl_id=agreement,
        level_code=_LEVELS[agreement],
        run=PayrollRun.thirteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        events=(event,),
    )
    accrual = run_accrual(request, load_ccnl(agreement), paid_on)
    assert accrual is not None
    return accrual.fraction


@pytest.mark.parametrize("agreement", _EACH)
@pytest.mark.parametrize(("before", "share"), [(100, None), (300, "0.9"), (450, "0.5")])
def test_the_rateo_of_a_sick_day_follows_its_pay(
    agreement: str, before: int, share: str | None
) -> None:
    """Nine months whole, three at 90%, six at 50%: the rateo is cut as the pay."""
    day = date(2026, 3, 10)
    illness = SicknessEpisode("illness", day - timedelta(days=before), day)
    shares = reduced_shares(load_ccnl(agreement), (illness,))
    assert shares.get(day) == (None if share is None else Decimal(share))


@pytest.mark.parametrize("agreement", _EACH)
def test_parental_leave_cuts_no_rateo(agreement: str) -> None:
    """A month of leave at 30% leaves the thirteenth whole.

    Public health, a nurse: 2,174.27 and not 2,047.44 (126.83 less).
    """
    assert reduced_shares(load_ccnl(agreement), (_PARENTAL,)) == {}
    assert _year(agreement, _PARENTAL) == 1


@pytest.mark.parametrize(
    ("agreement", "monthly", "paid"),
    [
        pytest.param(
            "funzioni-locali-aran",
            "2019.63",
            "1933.86",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-authorities",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            "1834.56",
            "1758.12",
            marks=pytest.mark.census("funzioni-centrali-aran"),
            id="ministries",
        ),
        pytest.param(
            _HEALTH,
            "6024.33",
            "5768.50",
            marks=pytest.mark.census("dirigenza-sanitaria-area-sanita-aran"),
            id="health-manager",
        ),
        pytest.param(
            _MEDICAL,
            "6667.00",
            "6383.88",
            marks=pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran"),
            id="physician",
        ),
    ],
)
def test_a_suspended_march_costs_half_a_rateo(
    agreement: str, monthly: str, paid: str
) -> None:
    """DECLARED READING: the indemnity reduces the pay, it does not cancel it.

    Counted by days, 365 - 31 / 2 = 349.5: local authorities 2,019.63 x
    349.5 / 365 = 1,933.86 (85.77 less), managers 6,024.33 to 5,768.50 and
    6,667.00 to 6,383.88. Counted by whole months, ministries: 1,834.56 x
    11.5 / 12 = 1,758.12.
    """
    share = _year(agreement, _SUSPENSION)
    assert round(share * Decimal(monthly), 2) == Decimal(paid)


@pytest.mark.parametrize(
    ("agreement", "disciplinary", "paid"),
    [
        pytest.param(
            "funzioni-locali-aran",
            True,
            "0",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-authorities-none",
        ),
        pytest.param(
            "funzioni-locali-aran",
            False,
            "497.99",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-authorities-other-dismissal",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            True,
            "458.64",
            marks=pytest.mark.census("funzioni-centrali-aran"),
            id="ministries",
        ),
        pytest.param(
            "sanita-aran",
            True,
            "543.57",
            marks=pytest.mark.census("sanita-aran"),
            id="public-health",
        ),
    ],
)
def test_a_disciplinary_dismissal_takes_the_ratei_of_local_staff_alone(
    agreement: str, *, disciplinary: bool, paid: str
) -> None:
    """Art. 75(7): "non sono dovuti al personale cessato [...] per motivi disciplinari".

    Exit on 31 March 2026. Local authorities 2,019.63 x 90 / 365 = 497.99 or
    nothing. The other texts take away the ratei of unpaid periods only:
    ministries 1,834.56 x 3 / 12 = 458.64; public health, tabellare, advance and
    function pay, (2,076.58 + 20.77 + 76.92) x 3 / 12 = 543.57.
    """
    result = commercio_run(
        ccnl_id=agreement,
        level_code=_LEVELS[agreement],
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.DISMISSAL,
            disciplinary_dismissal=disciplinary,
        ),
    )
    ratei = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
    assert sum(ratei, Decimal(0)) == Decimal(paid)
