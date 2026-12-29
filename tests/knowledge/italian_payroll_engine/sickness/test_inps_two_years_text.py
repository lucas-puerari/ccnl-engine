"""INPS circ. 145/1993 point 6: a sickness across the new year.

"quando nell'anno di insorgenza dell'evento non e' stato raggiunto il massimo
assistibile annuo, la malattia in corso al 31 dicembre e' autonomamente
indennizzabile a partire dal 1' gennaio successivo, per un massimo di
ulteriori 180 giorni"; "quando [...] e' stato raggiunto prima del 31 dicembre,
il ripristino [...] non e' automatico, ma subordinato alle condizioni previste
dalla circolare n. 144/1988 (permanenza del rapporto di lavoro, con oneri
retributivi, sia pure limitati, a carico dell'azienda)".

April 2026, pay hired in 2010, a sickness of day 183 to 212 from 1 October 2025:

- Turismo (alberghi) level 4: 1,825.94 a month, INPS 66.66% = 1,217.17;
- Terme level 5: 1,520.91, INPS 1,013.84; the employer pays nothing past the
  sixth month, so a sickness from 1 May 2025, whose 180 days ended on 27
  October, starts again with a notice; one from 1 January 2025, whose 300 days
  of comporto ended on 27 October, does not;
- Turismo, July after 151 sick days to 31 May and a new illness from 15 June:
  29 days are left, to 13 July.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_HIRED = date(2010, 1, 1)
_UNPAID = "sickness_inps_new_year_unpaid"
_SUSPENDED = "sickness_inps_new_year_suspended"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "start", "month", "inps", "notice"),
    [
        ("turismo-federalberghi", "4", date(2025, 10, 1), 4, "1217.17", None),
        ("turismo-federalberghi", "4", date(2025, 10, 1), 7, None, None),
        ("aziende-termali-federterme", "5", date(2025, 10, 1), 4, "1013.84", None),
        ("aziende-termali-federterme", "5", date(2025, 5, 1), 4, "1013.84", _UNPAID),
        ("aziende-termali-federterme", "5", date(2025, 1, 1), 4, None, _SUSPENDED),
        ("aziende-termali-federterme", "5", date(2024, 10, 1), 4, None, None),
        ("edilizia-ance", "3", date(2025, 5, 1), 1, "1277.91", None),
    ],
    ids=[
        "below-180",
        "after-29-june",
        "terme-below-180",
        "terme-no-pay",
        "terme-comporto-ended",
        "third-year",
        "operaio-edile-paid-by-the-hour",
    ],
)
def test_inps_pays_the_second_year(
    ccnl_id: str,
    level: str,
    start: date,
    month: int,
    inps: str | None,
    notice: str | None,
) -> None:
    """The INPS share of a month of 2026 and the notice of a job without pay."""
    result = commercio_run(
        SicknessEpisode("s", start, date(2026, 9, 30)),
        month=month,
        ccnl_id=ccnl_id,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(_HIRED, None),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_inps")]
    notices = [i.code for i in result.issues if i.code in {_UNPAID, _SUSPENDED}]

    assert paid == ([] if inps is None else [Decimal(inps)])
    assert notices == ([] if notice is None else [notice])


def test_two_illnesses_of_a_year_share_the_180_days() -> None:
    """151 days to 31 May 2026 and 29 from 15 June: INPS ends on 13 July.

    5 July is day 21, at 66.66%.
    """
    earlier = SicknessEpisode("p", date(2026, 1, 1), date(2026, 5, 31))
    zero = PeriodState.zero()
    state = replace(zero, accrual=replace(zero.accrual, sickness_episodes=(earlier,)))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=state,
            facts=PeriodFacts(
                events=(SicknessEpisode("s", date(2026, 6, 15), date(2026, 9, 30)),)
            ),
        )
    )
    segments = next(
        d.inputs["segments"] for d in result.decisions if d.capability == "sickness"
    )
    paid = [s for s in str(segments).split(";") if "inps=0:" not in s]
    assert paid[-1].startswith("2026-07-05..2026-07-13:")


def test_a_new_year_does_not_lengthen_a_fixed_term() -> None:
    """120 days of work: the sickness is paid to 28 January 2026, day 120."""
    result = commercio_run(
        SicknessEpisode(
            "s", date(2025, 10, 1), date(2026, 2, 28), prior_worked_days=120
        ),
        month=1,
        contract_type=FixedTerm(qualifying_years=0),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 12, 31)),
    )
    segments = next(
        d.inputs["segments"] for d in result.decisions if d.capability == "sickness"
    )
    assert "2026-01-29..2026-01-31:fixed_term_limit:" in str(segments)
    assert "2026-01-28:indemnified:" in str(segments)
