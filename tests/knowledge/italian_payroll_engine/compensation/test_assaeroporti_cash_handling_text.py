"""Assaeroporti art. G27: which institutes count the cash handling allowance.

PDF p. 42: "una indennità in misura pari al 10% del minimo tabellare mensile e
dell'indennità di contingenza del livello di appartenenza".  Art. G19 (p. 37)
closes the "retribuzione mensile di fatto" on the stipendio di fatto and the
contingenza, and puts "eventuali ulteriori indennità" apart; the 13th (art.
G29), the 14th (art. G30), the hourly quota (art. G28) and the quota of a
holiday on a Sunday (art. G17) are measured on that pay.  "Tutte le indennità
continuative di ammontare determinato" are in the TFR (art. G19 c. 4).

By hand, level 5: 1233.18 + 520.40 = 1753.58 to June 2026, 1289.77 + 520.40 =
1810.17 from July; allowance 175.36 and 181.02, EDR 39.93.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("trasporto-aereo-assaeroporti")

_ID = "trasporto-aereo-assaeroporti"
_CODE = "IND_MANEGGIO_DENARO"
_HIRED = date(2025, 6, 1)


def _run(
    run: PayrollRun,
    paid_on: date,
    *events: NoticeIndemnityEvent | OvertimeEvent,
    ended: date | None = None,
) -> PeriodResult:
    period = (
        EmploymentPeriod(_HIRED)
        if ended is None
        else EmploymentPeriod(
            _HIRED, ended, ended_by=TerminationCause.DISMISSAL, just_cause=False
        )
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid_on,
            employment=Employment(
                ccnl_id=_ID,
                level_code="5",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset({"cassiere"}),
                contract_type=Permanent(),
                employment_period=period,
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _amounts(result: PeriodResult, part: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if part in i.item_id]


@pytest.mark.parametrize(
    ("run", "paid_on", "salary"),
    [
        (PayrollRun.fourteenth(2026, 6), date(2026, 6, 26), "1233.18"),
        (PayrollRun.thirteenth(2026, 12), date(2026, 12, 18), "1289.77"),
    ],
    ids=["fourteenth", "thirteenth"],
)
def test_the_extra_months_do_not_hold_it(
    run: PayrollRun, paid_on: date, salary: str
) -> None:
    """The 14th is 1753.58 (with it 1928.94), the 13th 1810.17 (1991.19)."""
    extra = _run(run, paid_on)

    assert _amounts(extra, _CODE) == []
    assert _amounts(extra, "base_salary") == [Decimal(salary)]
    assert _amounts(extra, "CONTINGENZA") == [Decimal("520.40")]


def test_a_month_pays_it_and_the_tfr_counts_it() -> None:
    """(1753.58 + 39.93 + 175.36) / 13.5 = 145.84, less 0.50%, 9.84: 135.99."""
    march = _run(PayrollRun.regular(2026, 3), date(2026, 3, 27))

    assert _amounts(march, _CODE) == [Decimal("175.36")]
    assert _amounts(march, "tfr_2026") == [Decimal("135.99")]


def test_a_holiday_on_sunday_does_not_hold_it() -> None:
    """1 November 2026: 1810.17 / 26 = 69.62 (with it 76.58)."""
    november = _run(PayrollRun.regular(2026, 11), date(2026, 11, 27))

    assert _amounts(november, "sunday_holiday") == [Decimal("69.62")]


def test_the_hourly_base_does_not_hold_it() -> None:
    """Ten weekday hours in March: 1753.58 / 173 x 1.25 x 10 (with it 139.37)."""
    hours = OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=OvertimeKind.WEEKDAY)
    march = _run(PayrollRun.regular(2026, 3), date(2026, 3, 27), hours)

    assert [i.amount for i in march.pay_items if i.kind == "overtime_earning"] == [
        Decimal("126.70")
    ]


def test_the_notice_indemnity_holds_it_without_ratei() -> None:
    """(1753.58 x 14 + 175.36 x 12) / 12 = 2221.20 (with ratei 2250.43)."""
    ended = date(2026, 3, 10)
    result = _run(
        PayrollRun.regular(2026, 3),
        date(2026, 3, 27),
        NoticeIndemnityEvent(ended),
        ended=ended,
    )

    assert [i.amount for i in result.pay_items if "notice" in i.kind] == [
        Decimal("2221.20")
    ]


def test_every_level_pays_it_on_twelve_months() -> None:
    """The eleven levels carry the same marks."""
    marks = [
        (a.months_per_year, a.tfr_relevant, a.indemnity_relevant)
        for level in load_ccnl(_ID).levels
        for a in level.fixed_allowances
        if a.code == _CODE
    ]

    assert marks == [(12, True, True)] * 11
