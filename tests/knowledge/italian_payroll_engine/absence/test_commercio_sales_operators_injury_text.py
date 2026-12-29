"""Commercio, operatori di vendita: the work injury of protocol art. 12.

2026 text, PDF pp. 498-499: "Al lavoratore non in prova che debba
interrompere il servizio a causa di infortunio o malattia sarà riservato il
seguente trattamento: a) Fino a 6 anni 8 5 3 / b) Oltre 6 anni 12 8 4", and
the Chiarimento a verbale: "il trattamento economico per infortunio di cui al
primo comma dell'art. 12 è comprensivo dell'indennità a carico dell'INAIL".

An OV1 injured on Friday 9 January 2026, 1717.04 a month (1187.00 and the
contingenza 530.04). The INAIL day is 1717.04 / 168 x 40 / 6 x 14 / 12
for the 13th and 14th = 79.4926.
January: the two working days of carenza (Saturday 10 and Monday 12) are paid
in full, 1717.04 * 2 / 26 = 132.08, where level 4 takes 60%.  March, days 52
to 82: the full pay 1717.04 less the INAIL 60% of 31 days, 1478.56, is
238.48. July is past the five calendar months of full pay, which run from 10
January, the day after the injury, to 9 June: at half pay, below the INAIL
75%, the employer adds nothing; over six years of service the eight months
still run.  June holds nine days of full pay, eight of its 26 working days from
Monday to Saturday: 1717.04 x 8 / 26 = 528.32 less the INAIL 75% of nine days,
536.58, gives no top-up; Tuesday 2 June, a holiday, is brought to the whole
day: 1717.04 / 26 = 66.04 less 75% of 79.4926, 59.62, is 6.42.  July in full
over six years gives none either.  Half-pay days do not reduce full-pay days.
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_CCNL = "commercio-confcommercio"
_RECENT = date(2025, 1, 1)
_SENIOR = date(2019, 1, 1)


def _lines(level: str, month: int, hired: date) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31)),)
            ),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.rsplit("_", 1)[1] in {"crnz", "intg"}
    }


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("months", "half", "none"), [(12, 5, 8), (71, 5, 8), (72, 8, 12)]
)
def test_the_bands_of_the_table(months: int, half: int, none: int) -> None:
    """Full from the day after, half after 5 or 8 months, then nothing."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    for level in ("OV1", "OV2"):
        rules = work.injury_rules_by_level[level].for_worker(
            apprentice=False, seniority_months=months
        )
        assert rules.carenza_rate == Decimal(1)
        assert rules.net_basis is False
        assert [
            (b.day_from, b.month_from, b.rate) for b in rules.integration_bands
        ] == [
            (4, None, Decimal(1)),
            (None, half, Decimal("0.5")),
            (None, none, Decimal(0)),
        ]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "month", "hired", "expected"),
    [
        ("OV1", 1, _RECENT, Decimal("132.08")),
        ("4", 1, _RECENT, Decimal("82.23")),
    ],
)
def test_the_carenza_is_paid_in_full(
    level: str, month: int, hired: date, expected: Decimal
) -> None:
    """Two working days of carenza: 100% for OV1, 60% for level 4 (art. 193)."""
    assert _lines(level, month, hired)["crnz"] == expected


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("month", "hired", "expected"),
    [
        (3, _RECENT, Decimal("238.48")),
        (6, _RECENT, Decimal("6.42")),
        (7, _RECENT, None),
        (7, _SENIOR, None),
    ],
    ids=["full_pay", "full_then_half", "half_pay_below_inail", "over_six_years"],
)
def test_the_top_up_of_the_inail(
    month: int, hired: date, expected: Decimal | None
) -> None:
    """The employer tops the INAIL up to the pay of the table."""
    assert _lines("OV1", month, hired).get("intg") == expected
