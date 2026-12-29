"""The commissions and the diaria fissa in the TFR of a sickness, injury or leave.

For a suspension of art. 2110 c.c. "deve essere computato nella quota annua della
retribuzione utile al calcolo del trattamento di fine rapporto l'equivalente della
retribuzione a cui il lavoratore avrebbe avuto diritto in caso di normale svolgimento
del rapporto di lavoro": Commercio art. 253 (2026 text, PDF p. 246), DMO art. 233
(PDF p. 64), Confesercenti art. 253 (2026 text, p. 164), after art. 2120 c. 3 c.c.
Their lists of the sums left out do not name the commissions, and leave out of a
continuous diaria "una quota [...] pari all'ammontare esente dall'IRPEF"; of a diaria
fissa the protocols make 50% "parte integrante della retribuzione".  Alimentaristi
cooperative art. 57 (text of 2019-2023, p. 109; renewal of 2024, PDF p. 57) counts
"provvigioni [...] di carattere non occasionale per VV.PP.", "anche nei casi delle
assenze dal lavoro previste dal 3° comma dell'art. 2120 C.C.".

By hand, March 2026, 500 of average commissions, or 1,000 of diaria with its half of
500: a whole month away adds 500 to the base, as 500 of commissions do at work; five
working days, 500 x 5 / 26 = 96.15; ten, 192.31; the twenty-two working days of a
leave taken by days, 423.08; four hours of a day of 8, 500 x 4 / 168 = 11.90.  Five
days are 96.15 / 13.5 = 7.12 of TFR, a month 37.04.  The first three days of the
illness, paid by the CCNL or not, count like the others, and so do the days past the
comporto while the employment goes on: the cause is still the illness, and c. 3 sets
no end.  The other reading, that the protection of art. 2110 c.c. ends with the
comporto, would take out the fixed pay too.

The law keeps the pay for the injury, the sickness, the pregnancy and the puerperium;
D.Lgs. 151/2001 art. 29 treats the paternity leave as the maternity, and the leave of
D.Lgs. 80/2015 art. 24 counts for the TFR.  It does not name the parental leave, the
permits of L. 104/1992 and an unpaid absence: they add none.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_ENGINE = PayrollEngine.bundled()
_COMMERCIO, _VP = "commercio-confcommercio", "alimentaristi-cooperative-e016"
_LEVEL = {
    _COMMERCIO: "OV1",
    "dmo-federdistribuzione": "OV1",
    "terziario-confesercenti": "OV1",
    _VP: "2",
}
_EVERY = [
    pytest.param(ccnl, marks=pytest.mark.census(ccnl), id=ccnl) for ccnl in _LEVEL
]
_START, _FRIDAY, _END = date(2026, 3, 1), date(2026, 3, 6), date(2026, 3, 31)
_MONDAY = date(2026, 3, 2)
_WORKING = tuple(
    day for day in (_START + timedelta(i) for i in range(31)) if day.weekday() < 5
)


def _run(
    *events: WorkEvent,
    ccnl: str = _COMMERCIO,
    level: str | None = None,
    average: str | None = "0",
    fixed: str = "5000",
    diaria: str | None = None,
    hired: date = date(2020, 1, 1),
    state: PeriodState | None = None,
) -> PeriodResult:
    """Return March 2026 of a worker paid also by commission.

    Returns:
        The result of the run.
    """
    commission = (
        None
        if average is None
        else CommissionFacts(
            twelve_month_average=Decimal(average),
            fixed_part=Decimal(fixed) if ccnl != _VP else None,
        )
    )
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level or _LEVEL[ccnl],
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset({"viaggiatore_piazzista"} if ccnl == _VP else ()),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=state or PeriodState.zero(),
            facts=PeriodFacts(
                events=events,
                commission=commission,
                agreed_diaria_average=None if diaria is None else Decimal(diaria),
                agreed_diaria_days=None if diaria is None else Decimal(0),
            ),
        )
    )


def _base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


def _quota(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"), Decimal(0)
    )


_SUSPENSIONS = [
    pytest.param(SicknessEpisode("a", _MONDAY, _FRIDAY), "96.15", id="sickness-week"),
    pytest.param(SicknessEpisode("a", _START, _END), "500.00", id="sickness-month"),
    pytest.param(WorkInjuryEvent(_START, _FRIDAY), "96.15", id="injury-week"),
    pytest.param(WorkInjuryEvent(date(2026, 2, 27), _END), "500", id="injury-month"),
    pytest.param(MaternityLeaveEvent(_MONDAY, _FRIDAY), "96.15", id="maternity-week"),
    pytest.param(MaternityLeaveEvent(_START, _END), "500.00", id="maternity-month"),
    pytest.param(PaternityLeaveEvent(_WORKING[:10]), "192.31", id="paternity"),
    pytest.param(GenderViolenceLeaveEvent(_WORKING), "423.08", id="violence"),
]


@pytest.mark.parametrize("ccnl", _EVERY)
@pytest.mark.parametrize(("event", "added"), _SUSPENSIONS)
def test_the_average_commissions_enter_the_base(
    ccnl: str, event: WorkEvent, added: str
) -> None:
    """The share of the days away, whatever the CCNL pays for them."""
    without = _run(event, ccnl=ccnl)
    assert _base(without) == _base(_run(ccnl=ccnl))
    assert _base(_run(event, ccnl=ccnl, average="500")) - _base(without) == Decimal(
        added
    )


@pytest.mark.parametrize("ccnl", _EVERY)
def test_a_month_away_is_a_month_at_work(ccnl: str) -> None:
    """500 of commissions earned, or 500 of average in a month of sickness."""
    sales = BonusEvent(date(2026, 3, 20), Decimal(500), kind="commission")
    away = _run(SicknessEpisode("a", _START, _END), ccnl=ccnl, average="500")
    assert _base(away) == _base(_run(sales, ccnl=ccnl, average="500"))


@pytest.mark.parametrize("ccnl", _EVERY[:3])
@pytest.mark.parametrize(("event", "added"), _SUSPENSIONS)
def test_the_pay_half_of_the_diaria_enters_the_base(
    ccnl: str, event: WorkEvent, added: str
) -> None:
    """1,000 of average diaria: 500 is pay, the other half never enters."""
    difference = _base(_run(event, ccnl=ccnl, diaria="1000")) - _base(
        _run(event, ccnl=ccnl)
    )
    assert difference == Decimal(added)


@pytest.mark.parametrize("ccnl", _EVERY)
@pytest.mark.parametrize(
    "event",
    [
        ParentalLeaveEvent(
            _MONDAY, _FRIDAY, date(2025, 6, 1), ParentalLeaveTaken(0, 0, 0)
        ),
        DisabilityPermitEvent(_WORKING[1:4]),
        AbsenceEvent(
            _MONDAY,
            Decimal(40),
            hourly_rate=Decimal(10),
            end_date=_FRIDAY,
            working_days=5,
            no_pay_due=True,
        ),
    ],
    ids=["parental", "disability-permit", "unpaid"],
)
def test_the_other_absences_add_none(ccnl: str, event: WorkEvent) -> None:
    """Not among the causes of art. 2110 c.c."""
    away = _run(event, ccnl=ccnl, average="500")
    assert _base(away) == _base(_run(event, ccnl=ccnl))


@pytest.mark.census("commercio-confcommercio")
def test_past_the_comporto_the_average_still_enters_the_base() -> None:
    """The 180 days of art. 190 are over; the cause is still the illness."""
    illness = SicknessEpisode("a", date(2025, 8, 1), _END)
    away = _run(illness, level="4", average="500")
    assert "sickness_beyond_comporto" in {i.code for i in away.issues}
    assert _base(away) - _base(_run(illness, level="4")) == Decimal("500.00")


@pytest.mark.census("commercio-confcommercio")
def test_an_unpaid_leave_after_the_comporto_adds_nothing() -> None:
    """Art. 196: asked when the 180 days are over, "senza retribuzione"."""
    zero = PeriodState.zero()
    illness = SicknessEpisode("a", date(2025, 8, 1), date(2026, 2, 28))
    state = replace(zero, accrual=replace(zero.accrual, sickness_episodes=(illness,)))
    leave = AbsenceEvent(
        _START,
        Decimal(176),
        end_date=_END,
        working_days=22,
        no_pay_due=True,
    )
    assert _base(_run(leave, level="4", average="500", state=state)) == 0


@pytest.mark.census("commercio-confcommercio")
def test_five_days_are_7_12_of_tfr() -> None:
    """The paternity leave, whose pay holds no commission: 96.15 / 13.5."""
    leave = PaternityLeaveEvent(_WORKING[:5])
    added = _quota(_run(leave, average="500")) - _quota(_run(leave))
    assert added == Decimal("7.12")


@pytest.mark.census("commercio-confcommercio")
def test_an_hour_of_the_violence_leave_is_a_168th() -> None:
    """Four hours of a day: 500 x 4 / 168."""
    leave = GenderViolenceLeaveEvent((), hours=(LeaveHours(_MONDAY, Decimal(4)),))
    added = _base(_run(leave, average="500")) - _base(_run(leave))
    assert added == Decimal("11.90")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    "event",
    [
        SicknessEpisode("a", _MONDAY, _FRIDAY),
        WorkInjuryEvent(_START, _FRIDAY),
        MaternityLeaveEvent(_MONDAY, _FRIDAY),
        PaternityLeaveEvent(
            _WORKING[:5],
            paternity_base_pay=InpsSicknessBase(Decimal(2217), Decimal(0)),
        ),
        GenderViolenceLeaveEvent(_WORKING[:5]),
    ],
    ids=["sickness", "injury", "maternity", "paternity", "violence"],
)
def test_the_minimum_of_the_month_is_not_added_to_the_average(event: WorkEvent) -> None:
    """A fixed part of 1,187.00: the days on the average pass the 59.35 left.

    1,187.00 x 5% = 59.35 would top up a month without commissions; 96.15 of the
    days covers it.  1,187.00 + 530.04 of the other elements + 96.15 = 1,813.19.
    """
    away = _run(event, average="500", fixed="1187.00", hired=date(2025, 1, 1))
    assert _base(away) == Decimal("1813.19")


@pytest.mark.census("commercio-confcommercio")
def test_the_waiting_days_the_ccnl_does_not_pay_count_too() -> None:
    """Art. 191: from the fifth illness of the year the first three days are unpaid.

    The base keeps their fixed pay and takes their average: 500 x 3 / 26 = 57.69.
    """
    earlier = tuple(
        SicknessEpisode(f"e{i}", day, day, short_absence_exempt=False)
        for i, day in enumerate((
            date(2026, 1, 8),
            date(2026, 1, 20),
            date(2026, 2, 3),
            date(2026, 2, 17),
        ))
    )
    fifth = SicknessEpisode(
        "fifth", _MONDAY, date(2026, 3, 4), short_absence_exempt=False
    )
    zero = PeriodState.zero()
    state = replace(zero, accrual=replace(zero.accrual, sickness_episodes=earlier))
    away, without = (
        _run(fifth, level="4", average=a, state=state) for a in ("500", "0")
    )
    assert not [i for i in away.pay_items if i.item_id.endswith("_crnz")]
    assert _base(away) - _base(without) == Decimal("57.69")
    assert _base(without) == _base(_run(level="4"))


@pytest.mark.census("commercio-confcommercio")
def test_the_paternity_asks_the_average_for_the_tfr() -> None:
    """INPS pays the days: one blocker, on the TFR."""
    away = _run(PaternityLeaveEvent(_WORKING[:5]), average=None)
    asked = [
        (i.fact, i.capability) for i in away.issues if i.code.startswith("commission_")
    ]
    assert asked == [("twelve_month_average", "tfr")]


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_average_the_tfr_alone_holds_is_asked() -> None:
    """The run names the field; a month at work asks nothing."""
    away = _run(SicknessEpisode("a", _MONDAY, _FRIDAY), ccnl=_VP, average=None)
    (issue,) = (i for i in away.issues if i.code.startswith("commission_"))
    assert (issue.fact, issue.capability) == ("twelve_month_average", "tfr")
    assert issue.message == (
        "the worker is paid by commission and the TFR of the sickness, injury or "
        "leave holds their average, which is not stated: the TFR base holds the "
        "fixed part only; state CommissionFacts.twelve_month_average, zero for none"
    )
    at_work = _run(ccnl=_VP, average=None)
    assert not [i for i in at_work.issues if i.code.startswith("commission_")]
