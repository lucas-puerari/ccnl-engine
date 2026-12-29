"""Terme Federterme art. 20: the pay and the extra hours of a part-time worker.

CCNL of 8 October 2024 (PDF 5032131e3e37, pp. 35-36):

- XI 3): the pay "secondo criteri di proporzionalità all'entità della
  prestazione lavorativa";
- XI 3) D): "Il superamento dell'orario di lavoro è ammesso [...] sempre con
  la normale retribuzione, nel limite di 60 ore annuali";
- V: the hours moved with "un preavviso di almeno quattro giorni [...]
  maggiorazione del 1,5% della retribuzione oraria globale", with less "pari
  al 3%";
- VIII: the hours added, "una quantità annua di ore non superiore a 60",
  "maggiorazione del 25%", with less notice "pari al 30%".

Level 5 in March 2026, no increments: 940.47 + 513.32 + 10.32 = 1,464.11, an
hour of 8.446951 over 173.33.  At 20 hours of 40: 470.24 + 256.66 + 5.16 =
732.06, each element rounded.  Eight hours: 67.58; at 1.5% 1.01, at 3% 2.03;
with 25% 84.47, with 30% 87.85.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "aziende-termali-federterme"
_HIRED = date(2026, 1, 1)
_LIMITS = {"supplementary_annual_limit_passed", "elastic_annual_limit_passed"}


def _march(kind: OvertimeKind | None = None, before: int = 0) -> PeriodResult:
    events = (
        ()
        if kind is None
        else (
            OvertimeEvent(
                date(2026, 3, 10),
                hours=Decimal(8),
                kind=kind,
                yearly_overtime_hours_before=Decimal(before),
            ),
        )
    )
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                pension_fund=NoPensionFund(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


@pytest.mark.census("aziende-termali-federterme")
def test_the_pay_is_proportional() -> None:
    """Twenty hours of forty: half of each element."""
    result = _march()
    paid = {i.item_id.rsplit("_", 1)[0]: i.amount for i in result.pay_items}

    assert paid["base_salary"] == Decimal("470.24")
    assert paid["allowance_CONTINGENZA"] == Decimal("256.66")
    assert paid["allowance_EDR"] == Decimal("5.16")
    assert result.period_gross == Decimal("732.06")


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "67.58"),
        (OvertimeKind.ELASTIC_PLACEMENT, "1.01"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "2.03"),
        (OvertimeKind.ELASTIC_INCREASE, "84.47"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "87.85"),
    ],
    ids=["supplementary", "moved", "moved-short", "added", "added-short"],
)
def test_eight_hours_of_each_kind(kind: OvertimeKind, amount: str) -> None:
    """The amount of the clause, with no notice up to the 60 hours of the year."""
    result = _march(kind, 52)

    assert result.period_gross == Decimal("732.06") + Decimal(amount)
    assert not _LIMITS & {i.code for i in result.issues}


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("kind", "code"),
    [
        (OvertimeKind.SUPPLEMENTARY, "supplementary_annual_limit_passed"),
        (OvertimeKind.ELASTIC_INCREASE, "elastic_annual_limit_passed"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "elastic_annual_limit_passed"),
    ],
)
def test_past_sixty_hours_a_notice(kind: OvertimeKind, code: str) -> None:
    """Hour 61 is paid as worked and noticed."""
    assert _LIMITS & {i.code for i in _march(kind, 53).issues} == {code}
