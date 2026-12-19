"""Logistica art. 63, sickness and work injury of section one (pp. 88-89).

Read on the page images:

- A c. 7-8: the job is kept 245 days within 24 months up to five years of
  service, 365 within 30 months beyond; the serious diseases of INPS circular
  95/2016 are left out of the count;
- A c. 12: "l'intera retribuzione globale mensile per 3 mesi e della metà di
  essa per altri 5 mesi" up to five years, "per 5 mesi e della metà di essa
  per altri 7" beyond, 18 months in full for the serious diseases;
- B c. 5 bis: "Durante il periodo di infortunio o malattia professionale
  l'Azienda riconoscerà al lavoratore il trattamento complessivo di cui
  comma 12 della precedente lettera A)".

The month counts as 30 days.  A worker injured from 9 January 2026 is on
days 51-81 in March and on days 113-143 in May: in March both seniorities
get the full pay; in May the junior one gets half, below the 75% of INAIL,
so no top-up, the senior one still the full pay.  A c. 14 subtracts only the part
of the indemnity for the monthly pay, grossed up by the worker's contributions;
the engine subtracts the whole indemnity: the census rows stay unverified.
The pay compared is the minimum, the EPA and the scatti.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_JUNIOR, _SENIOR = date(2025, 1, 1), date(2020, 1, 1)


def _injury_pay(month: int, hired: date, *, injured: bool = True) -> Decimal:
    events = (WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31)),)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_STAFF,
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=events if injured else ()),
        )
    )
    kinds = (
        ("_inail", "_intg")
        if injured
        else ("base_salary_", "seniority_", "allowance_EPA_")
    )
    return sum(
        (i.amount for i in result.pay_items if any(k in i.item_id for k in kinds)),
        Decimal(0),
    )


def _top_up(month: int, hired: date) -> Decimal:
    return _injury_pay(month, hired) - _injury_pay(month, hired, injured=False)


@pytest.mark.parametrize(
    ("month", "hired", "full"),
    [(3, _JUNIOR, True), (3, _SENIOR, True), (5, _SENIOR, True)],
    ids=["march-junior", "march-senior", "may-senior"],
)
def test_the_staff_injury_pays_the_full_monthly_pay(
    month: int, hired: date, *, full: bool
) -> None:
    """B c. 5 bis with A c. 12: INAIL and the top-up make the monthly pay."""
    assert (_top_up(month, hired) == 0) is full


def test_the_junior_staff_injury_after_three_months_is_inail_alone() -> None:
    """May, days 113-143: half the pay is below INAIL's 75%, no top-up."""
    assert _top_up(5, _JUNIOR) < 0


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_the_sickness_bands_of_section_one(ccnl: str) -> None:
    """A c. 7, 8 and 12, the month as 30 days."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None
    bands = [
        (
            b.seniority_months_from,
            b.full_pay_days,
            b.comporto_days,
            b.window_months,
            [(s.day_from, s.day_until, s.integration_rate) for s in b.steps],
        )
        for b in cumulation.bands
    ]

    assert bands == [
        (0, 90, 245, 24, [(91, 241, Decimal("0.5"))]),
        (60, 150, 365, 30, [(151, 361, Decimal("0.5"))]),
    ]
    assert cumulation.serious_illness is not None
    assert cumulation.serious_illness.full_pay_days == 540
    assert cumulation.serious_illness.outside_comporto is True
