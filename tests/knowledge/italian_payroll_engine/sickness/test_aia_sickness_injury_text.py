"""AIA art. 26, sickness and work injury (signed CCNL of 14 November 2023, p. 30).

"Nel caso di interruzione di servizio dovuta a malattia o ad infortunio il
dipendente avrà diritto al seguente trattamento: sei mesi di retribuzione
intera e sei mesi di mezza retribuzione", the six months as 183 days.  For
the oncological and chronic degenerative diseases "i primi sei mesi di
conservazione del posto saranno retribuiti al cinquanta per cento", the
comporto rising to eighteen months.

Sickness and work injury share the same twelve-month economic window.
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
    InpsBaseYtd,
    NoPensionFund,
    OpeningBalances,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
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


def _top_up(
    month: int,
    event: WorkInjuryEvent | None = None,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> Decimal:
    opening = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            sickness_episodes=earlier,
            sickness_known_from=_HIRED,
        )
    )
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
            opening_state=opening,
            facts=PeriodFacts(
                events=(event or WorkInjuryEvent(_START, date(2026, 12, 31)),)
            ),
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


@pytest.mark.parametrize(("year", "expected"), [(2025, "31.06"), (2026, "0.00")])
def test_august_injury_shares_the_rolling_sickness_window(
    year: int, expected: str
) -> None:
    """The 7 August quota is 77.65; INAIL pays 46.59, above the 50% target."""
    earlier = SicknessEpisode("earlier", date(year, 1, 1), date(year, 7, 2))
    injury = WorkInjuryEvent(
        date(2026, 8, 3), date(2026, 8, 7), inail_extra_months_pay=Decimal(0)
    )
    assert _top_up(8, injury, (earlier,)) == Decimal(expected)


def test_earlier_injury_halves_the_sickness_target() -> None:
    """183 injury days following 1 January leave a sickness quota of 50%."""
    work = load_ccnl(_AIA).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    worker = SicknessWorker(injury_spans=((_START, date(2026, 7, 3)),))
    rules = SickPayRules(
        load_sick_pay_rates(), True, work.sickness_rules, worker=worker
    )
    day = date(2026, 8, 7)
    treatment = rules.treatment(SicknessEpisode("sick", day, day), SicknessHistory())
    assert treatment(1, day).carenza_rate == Decimal("0.50")
