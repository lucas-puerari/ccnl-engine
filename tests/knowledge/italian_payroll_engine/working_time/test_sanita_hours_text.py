"""Comparto Sanità: the hour and the day of pay, by the text.

CCNL 27.10.2025 (pages of the PDF):

- Art. 27 c. 1 (p. 39): "L'orario di lavoro ordinario è di 36 ore settimanali".
- Art. 59 cc. 3-4 (p. 87): the day is the monthly pay "per 26", the hour "per
  156".
- Art. 31 c. 7 (p. 48): "una indennità oraria di euro 1,80 lorde".
- Art. 23 cc. 6-7 (pp. 34-35): an assignment "di valore superiore a 5.000 euro
  annui assorbe il compenso per il lavoro straordinario"; that of elevata
  complessità is 9,501 at least, that of media complessità 4,000 at least.
- Art. 59 c. 2 b) (p. 87): the retribuzione base is the tabellare "e dai
  differenziali economici di professionalità".
- Art. 68 c. 2 (p. 93): 5.00 a day of presence in the units listed, 1.50 for the
  operatore tecnico addetto all'assistenza.
- Art. 57 (p. 84): a strike of hours costs "la retribuzione di cui all'art. 59,
  comma 2, lett. b) [...] diviso 156" an hour, one of a day the same "diviso
  26".

CCNL 2.11.2022:

- Art. 47 cc. 7-8 (p. 70): the overtime hour is 1/156 of the retribuzione base
  "comprensiva del rateo di tredicesima mensilità", plus 15%, 30% or 50%.
- Art. 26 c. 9 (p. 40): the position allowance "assorbe il compenso per il
  lavoro straordinario".
- Art. 48 c. 3 (p. 71): the premium of the banked hours is paid at once.
- Art. 75 c. 5 (p. 112): the supplementary hour at the "retribuzione globale di
  fatto [...] maggiorata di una percentuale pari al 15 %".
- Art. 19 c. 1 (p. 29) and Tabella E (p. 167): a differenziale of the
  professionisti is 1,200 a year, "per 13 mensilità".
- Art. 84 c. 3 (p. 122): "multa di importo pari a quattro ore di retribuzione".

A nurse has 2,076.58 of tabellare and, with the allowances, 2,298.21 a month.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")

_DAY = date(2026, 3, 2)
_KIND = OvertimeKind


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (_KIND.WEEKDAY, "16.58"),
        (_KIND.NIGHT, "18.75"),
        (_KIND.HOLIDAY, "18.75"),
        (_KIND.NIGHT_HOLIDAY, "21.63"),
    ],
    ids=["day", "night", "holiday", "holiday-night"],
)
def test_the_overtime_hour(kind: OvertimeKind, amount: str) -> None:
    """2,076.58 x 13/12 / 156 is 14.4207, times 1.15, 1.30 or 1.50."""
    result = run(3, OvertimeEvent(_DAY, Decimal(1), kind=kind))

    assert paid(result, "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "32.00"),
        (HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(8)), "20.40"),
        (ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY, shifts=3), "6.21"),
    ],
    ids=["night", "holiday", "shift"],
)
def test_the_fixed_indennita_of_shifts(event: WorkEvent, amount: str) -> None:
    """Art. 67 cc. 2-4 of 2022-2024 (p. 91).

    8 hours at 4.00 at night and at 2.55 on a holiday, 3 days at 2.07.
    """
    assert paid(run(3, event), "_evt0") == Decimal(amount)


def test_the_position_allowance_absorbs_the_overtime() -> None:
    """No overtime hour is paid to the elevata qualificazione."""
    with pytest.raises(MissingRuleError, match="no overtime value"):
        run(3, OvertimeEvent(_DAY, Decimal(1)), level="ELEVATA_QUALIFICAZIONE")


@pytest.mark.parametrize(
    ("level", "role", "amount"),
    [
        ("PROFESSIONISTI", "incarico_elevato", "0"),
        ("PROFESSIONISTI", "incarico_medio", "16.58"),
        ("ASSISTENTI", "incarico_medio", "15.28"),
    ],
    ids=["9501-a-year", "4000-a-year", "assistant"],
)
def test_an_assignment_over_5000_absorbs_the_overtime(
    level: str, role: str, amount: str
) -> None:
    """Art. 23 c. 6 p. 34: below the threshold, the normal tariff applies.

    Art. 47 cc. 7-8 p. 70: tabellare x 13/12 / 156 x 1.15 gives 16.58
    on 2,076.58 or 15.28 on the Assistenti table of 1,913.48.
    """
    result = run(
        3,
        OvertimeEvent(_DAY, Decimal(1)),
        level=level,
        roles=frozenset({"infermiere", role}),
    )

    assert paid(result, "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("variable", "recall", "overtime", "gross"),
    [
        (70, False, "16.58", "2615.56"),
        (100, False, "0", "2628.98"),
        (100, True, "18.75", "2647.73"),
    ],
    ids=["4910-a-year", "5300-a-year", "certified-standby-call"],
)
def test_medium_assignment_uses_the_local_variable_award_for_absorption(
    variable: int, recall: bool, overtime: str, gross: str
) -> None:
    """Art. 23 c. 6 PDF p. 34 absorbs overtime above EUR 5,000 annually.

    March: EUR 2,298.21 - 76.92 + 307.69 + local variable pay. EUR 4,000
    plus 13 x EUR 70 leaves the weekday hour paid at EUR 16.58; EUR 4,000
    plus 13 x EUR 100 absorbs it. A certified night call still pays
    2,076.58 x 13/12 / 156 x 1.30 = EUR 18.75 (Art. 31 c. 6 p. 48).
    """
    event = OvertimeEvent(
        _DAY,
        Decimal(1),
        kind=_KIND.NIGHT if recall else _KIND.WEEKDAY,
        multiplier=Decimal("1.30") if recall else None,
    )
    result = run(
        3,
        event,
        roles=frozenset({"infermiere", "incarico_medio"}),
        elements=(IndividualElement("assignment_variable", Decimal(variable)),),
    )
    assert paid(result, "_evt0") == Decimal(overtime)
    assert gross_before_public_tfr(result) == Decimal(gross)


def test_the_banked_overtime() -> None:
    """Two hours: 2 x 14.4207 x 15% now, and two hours in the account."""
    result = run(3, OvertimeEvent(_DAY, Decimal(2), banked=True))
    account = {b.bucket: b.accrued for b in result.leave_balances}

    assert paid(result, "_evt0") == Decimal("4.33")
    assert account[LeaveBucket.BANCA_ORE] == Decimal(2)


def test_the_supplementary_hour_of_a_clerk() -> None:
    """An administrative assistente at 18 hours, every element paid 13 times.

    1,913.48 of tabellare, 71.53 of qualification and 19.13 of advance make
    2,004.14: x 13/12 / 156 x 1.15 is 16.0053 an hour.
    """
    result = run(
        3,
        OvertimeEvent(_DAY, Decimal(2), kind=_KIND.SUPPLEMENTARY),
        level="ASSISTENTI",
        roles=frozenset(),
        week=(18, 36),
    )

    assert paid(result, "_evt0") == Decimal("32.01")


@pytest.mark.parametrize(
    ("before", "amount"), [(0, "54.83"), (19, "58.01")], ids=["within", "crossing"]
)
def test_supplementary_hours_use_the_month_and_thirteenth_basis(
    before: int, amount: str
) -> None:
    """Arts. 75 and 94, PDF pp. 111-112 and 138.

    At 80 agreed monthly hours the limit is 20. The hour is
    (2,298.21 + 2,174.27 / 12) / 156. Three hours cost 54.83 at 115%;
    one at 115% and two at 125% cost 58.01.
    """
    event = OvertimeEvent(
        _DAY,
        Decimal(3),
        kind=_KIND.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(before),
        agreed_monthly_hours=Decimal(80),
    )

    assert paid(run(3, event, week=(18, 36)), "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "amount"), [(12, "21.60"), (6, "10.80")], ids=["turn", "half-turn"]
)
def test_the_standby_at_1_80_an_hour(hours: int, amount: str) -> None:
    """Twelve hours are 21.60, six are 10.80."""
    result = run(3, StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(hours)))

    assert paid(result, "_evt0") == Decimal(amount)


def test_a_strike_of_a_day() -> None:
    """2,076.58 / 26 off the pay."""
    strike = AbsenceEvent(
        _DAY,
        Decimal("7.2"),
        end_date=_DAY,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=False,
        reason="strike",
    )

    assert paid(run(3, strike), "_evt0") == Decimal("79.87")


@pytest.mark.parametrize(
    ("hours", "days", "reason", "withheld"),
    [
        ("7.2", 1, None, "88.39"),
        ("36", 5, None, "441.96"),
        ("2", None, None, "29.46"),
        ("72", 10, "disciplinary_suspension", "883.93"),
        ("7.2", None, None, "88.39"),
    ],
    ids=[
        "a-day",
        "a-week",
        "two-hours",
        "a-suspension-of-ten-days",
        "a-day-in-hours",
    ],
)
def test_an_unpaid_absence_takes_off_the_whole_pay(
    hours: str, days: int | None, reason: str | None, withheld: str
) -> None:
    """Art. 59 cc. 2-4: 2,298.21 of lett. c), over 26 a day and 156 an hour.

    The hours of a date stop at the day, our reading.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY + timedelta(days=days - 1),
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )

    assert paid(run(3, absence), "_evt0") == Decimal(withheld)


def test_unrecovered_permission_hours_reduce_monthly_pay() -> None:
    """2019-2021 Art. 55 c. 3, PDF p. 81: two hours not recovered.

    State the hours once the recovery window has expired: 2 x 2,298.21 / 156.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(2),
        reason="unrecovered_permission",
        no_pay_due=False,
        suspends_accrual=False,
    )

    assert paid(run(3, absence), "_evt0") == Decimal("29.46")


@pytest.mark.parametrize(
    ("hours", "withheld"), [(2, "26.62"), (7, "93.18")], ids=["two", "seven"]
)
def test_a_strike_of_some_hours(hours: int, withheld: str) -> None:
    """2,076.58 / 156 is 13.3114 for each hour, without the rateo of the overtime."""
    strike = AbsenceEvent(
        _DAY, Decimal(hours), no_pay_due=True, suspends_accrual=False, reason="strike"
    )

    assert paid(run(3, strike), "_evt0") == Decimal(withheld)


@pytest.mark.parametrize(
    ("stated", "withheld"), [("40", "40"), ("60", "53.25")], ids=["within", "above"]
)
def test_a_fine_stops_at_four_hours(stated: str, withheld: str) -> None:
    """4 x 2,076.58 / 156 at most."""
    result = run(3, DisciplinaryFineEvent(_DAY, Decimal(stated)))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal(withheld)


@pytest.mark.parametrize(
    ("level", "role", "amount"),
    [
        ("PROFESSIONISTI", "infermiere", "100.00"),
        ("SUPPORTO", "operatore_tecnico", "30.00"),
    ],
    ids=["nurse", "ota"],
)
def test_twenty_days_in_a_unit_of_art_68(level: str, role: str, amount: str) -> None:
    """20 x 5.00, or 20 x 1.50 in the support area."""
    days = ShiftWorkEvent(
        _DAY,
        hours=Decimal(144),
        kind=ShiftKind.DAY,
        shifts=20,
        service="unita_disagiata",
    )
    result = run(3, days, level=level, roles=frozenset({role}))

    assert paid(result, "_evt0") == Decimal(amount)


def _with_a_differenziale(*events: WorkEvent, **run_facts: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        individual_elements=(IndividualElement("dep", Decimal("92.31")),),
        **run_facts,
    )


def test_the_differenziale_in_the_pay_and_in_its_hour() -> None:
    """1,200 / 13 is 92.31 a month and in the tredicesima.

    The base is 2,168.89: x 13/12 / 156 x 1.15 is 17.32 an overtime hour, / 26 is
    83.42 a day of strike.
    """
    strike = AbsenceEvent(
        _DAY,
        Decimal("7.2"),
        end_date=_DAY,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=False,
        reason="strike",
    )
    december = PayrollRun.thirteenth(2026, 12)

    assert gross_before_public_tfr(_with_a_differenziale()) == Decimal("2390.52")
    assert gross_before_public_tfr(
        _with_a_differenziale(month=12, run=december)
    ) == Decimal("2266.58")
    overtime = _with_a_differenziale(OvertimeEvent(_DAY, Decimal(1)))
    assert paid(overtime, "_evt0") == Decimal("17.32")
    assert paid(_with_a_differenziale(strike), "_evt0") == Decimal("83.42")


_RIA = (IndividualElement("ria", Decimal(100)),)


def _strike(hours: str, days: int | None) -> AbsenceEvent:
    return AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY,
        working_days=days,
        no_pay_due=True,
        suspends_accrual=False,
        reason="strike",
    )


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        # 2,076.58 x 13/12 / 156 x 1.15 x 10.
        (OvertimeEvent(_DAY, Decimal(10)), "165.84"),
        # 2,076.58 / 26, and / 156 x 2.
        (_strike("7.2", 1), "79.87"),
        (_strike("2", None), "26.62"),
        # 2,076.58 / 156 x 4, our reading of "quattro ore di retribuzione".
        (DisciplinaryFineEvent(_DAY, Decimal(60)), "53.25"),
    ],
    ids=["overtime", "strike-day", "strike-hours", "fine"],
)
def test_a_ria_is_out_of_the_overtime_and_strike_hour(
    event: WorkEvent, amount: str
) -> None:
    """CCNL 2025 art. 59 c. 2 b), PDF p. 87: the tabellare and the differenziali.

    Art. 47 c. 7 of 2022 (p. 70) and art. 57 of 2025 (p. 84) name that base.  A
    RIA of 100.00 would add 7.98 to ten hours of overtime.
    """
    result = run(3, event, elements=_RIA)

    if isinstance(event, DisciplinaryFineEvent):
        (fine,) = (d for d in result.decisions if d.capability == "disciplinary_fine")
        assert fine.amount == Decimal(amount)
    else:
        assert paid(result, "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        # 2,298.21 + 100.00 = 2,398.21: / 26, and / 156 x 2.
        (replace(_strike("7.2", 1), no_pay_due=False, reason=None), "92.24"),
        (replace(_strike("2", None), no_pay_due=False, reason=None), "30.75"),
        # (2,398.21 + 2,274.27 / 12) / 156 x 3 x 1.15.
        (
            OvertimeEvent(
                _DAY,
                Decimal(3),
                kind=_KIND.SUPPLEMENTARY,
                supplementary_hours_before=Decimal(0),
                agreed_monthly_hours=Decimal(80),
            ),
            "57.23",
        ),
    ],
    ids=["unpaid-day", "unpaid-hours", "supplementary"],
)
def test_a_ria_stays_in_the_hours_of_the_whole_pay(
    event: WorkEvent, amount: str
) -> None:
    """CCNL 2025 art. 59 cc. 2 c) and 4, PDF p. 87; CCNL 2022 art. 75 c. 5, p. 112.

    An unpaid absence takes off the whole monthly pay and the supplementary
    hour is of the "retribuzione globale di fatto": both hold the RIA.
    """
    week = (18, 36) if isinstance(event, OvertimeEvent) else None
    result = run(3, event, elements=_RIA, week=week)

    assert paid(result, "_evt0") == Decimal(amount)


def _off(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "absence_deduction"]


@pytest.mark.parametrize(
    ("hours", "days", "reason", "withheld"),
    [
        ("3.6", 1, "strike", "39.93"),
        ("3.6", 1, None, "44.20"),
        ("2", None, "strike", "26.62"),
    ],
    ids=["strike-of-a-day", "unpaid-day", "strike-of-two-hours"],
)
def test_an_absence_of_a_part_timer_of_18_hours(
    hours: str, days: int | None, reason: str | None, withheld: str
) -> None:
    """Half of each pay over 26: 1,038.29 for a strike, 1,149.12 for a day off.

    An hour is worth the same as at full time, 2,076.58 / 156.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY,
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )

    result = commercio_run(
        absence,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )

    assert _off(result) == [Decimal(withheld)]


def test_a_strike_does_not_lower_the_limit_of_the_month() -> None:
    """One day at 79.87 and twenty-five at 88.39, whichever is stated first."""
    strike, rest = (
        AbsenceEvent(
            date(2026, 3, first),
            Decimal("7.2") * days,
            end_date=date(2026, 3, last),
            working_days=days,
            no_pay_due=False,
            suspends_accrual=False,
            reason=reason,
        )
        for first, last, days, reason in ((2, 2, 1, "strike"), (3, 31, 25, None))
    )

    assert _off(run(3, strike, rest)) == [Decimal("79.87"), Decimal("2209.82")]
    assert _off(run(3, rest, strike)) == [Decimal("2209.82"), Decimal("79.87")]


def test_the_hours_pay_between_the_two_signatures() -> None:
    """CCNL 2.11.2022, in force until 27 October 2025.

    - Art. 32 c. 6 (p. 52): the assignment "di complessità media ed elevata
      assorbe il compenso per il lavoro straordinario", with no threshold.
    - Art. 107 cc. 2 and 7 (pp. 150-151): 5.00 and 1.50 a day in the units "a
      decorrere dall'1 gennaio 2023".
    - Art. 44 c. 7 (p. 67): "una indennità oraria di euro 1,80 lorde", x 12 =
      21.60, from the day after the signature (Art. 2 c. 2, p. 10).
    """
    rules = load_ccnl("sanita-aran").work_rules
    assert rules is not None
    supplements, standby = rules.time_supplements, rules.standby_rules
    assert supplements is not None
    assert standby is not None
    turn = standby.turn_rate
    assert turn is not None
    absorbed = [b for b in supplements.overtime_bands if b.role == "incarico_elevato"]
    units = {
        b.code: b.rate
        for b in supplements.supplement_bands
        if b.service == "unita_disagiata"
    }
    assert len(absorbed) == 4
    for day in (date(2023, 1, 1), date(2025, 10, 27), date(2025, 10, 28)):
        assert {b.rate.value_at(day) for b in absorbed} == {Decimal(0)}
        assert units["U_UNIT_5"].value_at(day) == Decimal("5.00")
        assert units["U_UNIT_6"].value_at(day) == Decimal("1.50")
        assert turn.value_at(day) == Decimal("21.60")
    assert turn.periods[0].valid_from == date(2022, 11, 3)


@pytest.mark.parametrize(
    ("day", "supplement", "paid_hour", "amount"),
    [
        (date(2023, 1, 1), "0", False, "0.00"),
        (date(2024, 6, 1), "0", False, "0.00"),
        (date(2025, 10, 27), "0", False, "0.00"),
        (date(2025, 10, 28), "0.15", True, "165.84"),
    ],
    ids=["start", "historical", "last-day", "new-signature"],
)
def test_medium_assignment_overtime_bands_at_the_signature(
    day: date, supplement: str, paid_hour: bool, amount: str
) -> None:
    """Art. 32 c. 6 p. 52 absorbs all ordinary overtime until the new signature.

    Compare ten daytime hours at the 2024 table: 24,918.93 / 12 x 13 / 12
    / 156 x 1.15 x 10 = EUR 165.84 (Art. 47 cc. 7-8 p. 70), or zero if
    absorbed. The same normal rate applies from 28 Oct 2025 if the award
    does not exceed EUR 5,000 (2022-2024 Art. 23 c. 6 p. 34). Public runs
    do not cover the historical dates; check the dated tariff directly.
    """
    rules = load_ccnl("sanita-aran").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    [(band, rate)] = [
        (band, period.value)
        for band in rules.time_supplements.role_overtime_bands
        if band.role == "incarico_medio"
        and "weekday" in band.applies_to_kinds
        and "PROFESSIONISTI" in band.levels
        if (period := band.rate.period_at(day)) is not None and period.value is not None
    ]
    assert rate is not None
    assert rate == Decimal(supplement)
    assert band.hour_paid is paid_hour
    hourly = Decimal("24918.93") / 12 * 13 / 12 / 156
    assert (10 * hourly * (Decimal(band.hour_paid) + rate)).quantize(
        Decimal("0.01")
    ) == Decimal(amount)


def test_the_additional_services_start_the_day_after_the_signature() -> None:
    """CCNL 27.10.2025 Art. 32 c. 2 (p. 49), 50 an hour, in force by Art. 2 c. 2 (p. 7).

    "Gli effetti decorrono dal giorno successivo alla data di stipulazione".
    """
    rules = load_ccnl("sanita-aran").work_rules
    assert rules is not None
    separate = rules.separate_work
    assert separate is not None
    (period,) = separate.rates[0].rate.periods
    assert (period.valid_from, period.value) == (date(2025, 10, 28), Decimal(50))
