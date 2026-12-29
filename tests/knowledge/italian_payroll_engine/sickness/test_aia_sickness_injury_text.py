"""AIA art. 26, sickness and work injury (signed CCNL of 14 November 2023, p. 30).

"Nel caso di interruzione di servizio dovuta a malattia o ad infortunio il
dipendente avrà diritto al seguente trattamento: sei mesi di retribuzione
intera e sei mesi di mezza retribuzione", the six months as 183 days.  For
the oncological and chronic degenerative diseases "i primi sei mesi di
conservazione del posto saranno retribuiti al cinquanta per cento", the
comporto rising to eighteen months.

The clause sums sickness and injury within twelve months; the engine counts
each injury episode alone (the worker-favourable side), so the census rows
stay unverified.
"""

from __future__ import annotations

from datetime import date, timedelta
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
from italian_payroll_engine.events import SeriousIllnessKind, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("organizzazioni-allevatori-aia")

_AIA = "organizzazioni-allevatori-aia"
_START = date(2026, 1, 1)
_HIRED = date(2020, 1, 1)


def _day(number: int, kind: SeriousIllnessKind | None = None) -> tuple[bool, Decimal]:
    rules = load_ccnl(_AIA).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    episode = SicknessEpisode(
        "episode", _START, date(2027, 12, 31), serious_illness_kind=kind
    )
    pay = SickPayRules(load_sick_pay_rates(), True, rules.sickness_rules)
    day = pay.treatment(episode, SicknessHistory(()))(
        number, _START + timedelta(number - 1)
    )
    return day.beyond_comporto, day.rate


@pytest.mark.parametrize(
    ("number", "beyond", "rate"),
    [(183, False, "1"), (184, False, "0.5"), (365, False, "0.5"), (366, True, None)],
    ids=["day-183", "day-184", "day-365", "day-366"],
)
def test_six_months_full_and_six_half_then_the_comporto(
    number: int, *, beyond: bool, rate: str | None
) -> None:
    """183 days at the full pay, 182 at half, the comporto at 365."""
    out, paid = _day(number)
    assert out is beyond
    if rate is not None:
        assert paid == Decimal(rate)


def test_an_oncological_disease_keeps_half_pay_past_the_year() -> None:
    """Day 400 of an oncological disease: still kept, at 50%."""
    assert _day(400, SeriousIllnessKind.ONCOLOGICAL) == (False, Decimal("0.50"))


def _top_up(month: int) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_AIA,
                level_code="2/3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(WorkInjuryEvent(_START, date(2026, 12, 31)),)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")),
        Decimal(0),
    )


def test_an_injury_in_the_first_six_months_is_topped_up() -> None:
    """March, days 60-90: the employer tops INAIL up to the full pay."""
    assert _top_up(3) > 0


def test_an_injury_past_six_months_is_inail_alone() -> None:
    """August, days 213-243: half the pay is below INAIL's 75%, no top-up."""
    assert _top_up(8) == 0
