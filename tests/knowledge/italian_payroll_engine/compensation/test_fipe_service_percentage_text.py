"""The staff of the Pubblici esercizi paid by the service percentage.

CCNL of 8 February 2018 (PDF pages).  Level 4 in June 2026: 1,692.69 a month
(accordo integrativo of 26 June 2024, art. 161); a day is a 26th (art. 159),
65.10346, an hour a 172nd (art. 160), 9.84122.

- Art. 157 c. 2 (p. 116): "Per il personale tavoleggiante dei pubblici
  esercizi la retribuzione è costituita di norma, dalla percentuale di
  servizio"; art. 166 (p. 120): "L'indennità di contingenza non spetta al
  personale dei pubblici esercizi retribuito a percentuale".  The amount
  received takes the place of the table pay.
- Arts. 168-170 (pp. 121-122) and 270 (p. 178), examples on the net bills of
  the month: a restaurant of the first class at 12% on 17,000.00, 2,040.00;
  a bar of the second class at 18% on 12,000.00, 2,160.00; banquets at 12% on
  15,000.00, 1,800.00; a night venue at 16% on 5,000.00 of restaurant and 18%
  on 9,000.00 of the rest, 800.00 + 1,620.00 = 2,420.00.  The points of each
  worker are territorial (art. 167): the engine pays the amount received and
  does not check it against the limits.
- Art. 173 (p. 123): the relatives of the employer who serve at the tables
  have the percentage "nella misura dovuta al percentualista dipendente".
- Art. 174 (p. 123): the provincial measures of 31 October 1973 are frozen:
  the amount received holds them.
- Art. 175 (p. 123): to the maitres "oltre alla percentuale di servizio sarà
  corrisposta una integrazione fissa mensile", of the territorial agreement.
- Art. 126 c. 5 (p. 99): the overtime "è dato dalla percentuale stessa e
  dalle maggiorazioni": ten hours by day 9.84122 x 10 x 30% = 29.52, two by
  night 9.84122 x 2 x 60% = 11.81.
- Art. 132 cc. 2-3 (p. 103): a holiday, worked or not, pays "una giornata di
  retribuzione calcolata ai sensi dell'articolo 179", 65.10; worked, the
  percentage pays the hours and 20% of the table hour is added: eight hours,
  9.84122 x 8 x 20% = 15.75.
- Art. 141 (p. 108): the leaves of arts. 138-140 on the table pay: five days
  65.10346 x 5 = 325.52.  Art. 179 c. 1 (p. 125): so the ferie, three days
  195.31, and the permits, four hours 39.36.
- Art. 178 (p. 125): "la tredicesima mensilità nell'intera misura e la
  quattordicesima mensilità nella misura del 70 per cento": 1,692.69 and
  1,692.69 x 70% = 1,184.88.
- Art. 179 c. 2: the notice indemnity on the average of art. 2121 c.c., on
  the table pay "ove ciò non sia in alcun modo possibile" (c. 3).
- Art. 98 (p. 88): the sums of arts. 95-97 "saranno ragguagliati alla
  retribuzione di cui all'articolo179": on a season of four months 8% of the
  table pay, 1,692.69 x 8% = 135.42, on top of the percentage.
- Art. 182 c. 1 (p. 126): scatti "a tutto il personale": two of 33.05.
  Art. 179 c. 1 has the "eventuali scatti di anzianità" in the pay of the
  treatments, 1,692.69 + 66.10 = 1,758.79: ten overtime hours 1,758.79 / 172
  x 10 x 30% = 30.68, a holiday of eight hours x 20% = 16.36, the
  tredicesima 1,758.79 and the quattordicesima x 70% = 1,231.15 (art. 184
  c. 1 leaves them out "salvo quanto previsto dagli articoli 167 e seguenti").
- Art. 124 (p. 99): six night hours, 9.84122 x 6 x 25% = 14.76; art. 270
  c. 2: in the night venues the percentages "sono comprensive della
  maggiorazione per il lavoro notturno".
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
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.compensation.service_percentage.validators import (
    INDEMNITY_ON_TABLE,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    LeaveBucket,
    LeaveTakenEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    SicknessEpisode,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "pubblici-esercizi-fipe-angem"
_WAITER = "percentualista"
_NIGHT_VENUE = "percentualista_locale_notturno"
_DAY = date(2026, 6, 10)
_JUNE = PayrollRun.regular(2026, 6)
_BASE = "base_salary_earning"
_RECEIVED = Decimal(2000)


def _pay(
    received: Decimal | None = _RECEIVED,
    *events: WorkEvent,
    role: str = _WAITER,
    holidays: int = 0,
    run: PayrollRun = _JUNE,
    period: EmploymentPeriod | None = None,
    elements: tuple[IndividualElement, ...] = (),
    contract: Permanent | FixedTerm | None = None,
) -> PeriodResult:
    employed = period or EmploymentPeriod(date(2025, 1, 1))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                roles=frozenset({role}),
                contract_type=contract or Permanent(),
                employment_period=employed,
                seniority=SeniorityFact.since(
                    employed.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), options={"seasonal_business": "seasonal"}
            ),
            facts=PeriodFacts(
                events=events,
                service_percentage_pay=received,
                paid_holiday_days=PaidHolidayDays(holidays),
            ),
        )
    )


def _of(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _events(result: PeriodResult) -> list[Decimal]:
    return [e.amount for e in result.ledger_entries if "_evt" in e.entry_id]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("role", "received"),
    [
        (_WAITER, "2040.00"),
        (_WAITER, "2160.00"),
        (_WAITER, "1800.00"),
        (_NIGHT_VENUE, "2420.00"),
    ],
    ids=["restaurant", "bar", "banquets", "night-venue"],
)
def test_the_percentage_received_is_the_pay_of_the_month(
    role: str, received: str
) -> None:
    """Arts. 157 c. 2, 166-170 and 270: no table pay on top."""
    result = _pay(Decimal(received), role=role)

    assert _of(result, _BASE) == [Decimal(received)]
    assert result.period_gross == Decimal(received)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_maitre_has_the_fixed_integration_on_top() -> None:
    """Art. 175 c. 1: 150.00 of a territorial agreement, stated as an element."""
    fixed = IndividualElement(code="integrazione_art_175", monthly=Decimal(150))

    result = _pay(elements=(fixed,))

    assert _of(result, _BASE) == [_RECEIVED]
    assert result.period_gross == Decimal("2150.00")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("bucket", "quantity", "holidays", "expected"),
    [
        (LeaveBucket.FERIE, 3, 0, "2195.31"),
        (LeaveBucket.ROL, 4, 0, "2039.36"),
        (LeaveBucket.GIORNATE_PERMESSO, 5, 0, "2325.52"),
        (None, 0, 1, "2065.10"),
    ],
    ids=["ferie", "permits", "leaves-138-140", "holiday"],
)
def test_the_days_not_worked_are_paid_on_the_table(
    bucket: LeaveBucket | None, quantity: int, holidays: int, expected: str
) -> None:
    """Arts. 132, 141 and 179 c. 1, on top of the percentage."""
    events = (
        () if bucket is None else (LeaveTakenEvent(_DAY, bucket, Decimal(quantity)),)
    )

    result = _pay(_RECEIVED, *events, holidays=holidays)

    assert _of(result, _BASE) == [Decimal(expected)]
    assert not [
        i
        for i in result.issues
        if i.blocks and i.capability in {"base_salary", "leave"}
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("event", "role", "expected"),
    [
        (OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY), _WAITER, "29.52"),
        (OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.NIGHT), _WAITER, "11.81"),
        (HolidayWorkEvent(date(2026, 6, 2), hours=Decimal(8)), _WAITER, "15.75"),
        (NightShiftEvent(event_date=_DAY, hours=Decimal(6)), _WAITER, "14.76"),
        (NightShiftEvent(event_date=_DAY, hours=Decimal(6)), _NIGHT_VENUE, "0.00"),
        (
            OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.NIGHT),
            _NIGHT_VENUE,
            "11.81",
        ),
    ],
    ids=[
        "overtime",
        "night-overtime",
        "holiday",
        "night",
        "night-venue",
        "night-venue-overtime",
    ],
)
def test_the_hours_pay_the_supplement_alone(
    event: WorkEvent, role: str, expected: str
) -> None:
    """Arts. 124, 126 c. 5, 132 c. 3 and 270 c. 2."""
    result = _pay(_RECEIVED, event, role=role)

    assert _events(result) == [Decimal(expected)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("run", "expected"),
    [
        (PayrollRun.thirteenth(2026, 12), "1692.69"),
        (PayrollRun.fourteenth(2026, 6), "1184.88"),
    ],
    ids=["thirteenth", "fourteenth"],
)
def test_the_extra_months_are_on_the_table(run: PayrollRun, expected: str) -> None:
    """Art. 178: the whole table pay in December, 70% of it in the 14th."""
    assert _of(_pay(None, run=run), _BASE) == [Decimal(expected)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_end_pays_the_ratei_and_the_notice_on_the_table() -> None:
    """Arts. 178 and 179: 6/12 and 12/12 of the extra months, and a notice.

    1,692.69 x 6/12 = 846.35 (rounded up) and 1,692.69 x 70% = 1,184.88.
    """
    end = date(2026, 6, 30)

    result = _pay(
        _RECEIVED,
        NoticeIndemnityEvent(end),
        period=EmploymentPeriod(date(2025, 1, 1), end, TerminationCause.DISMISSAL),
    )

    assert _of(result, "extra_month_earning") == [
        Decimal("846.35"),
        Decimal("1184.88"),
    ]
    (notice,) = [i for i in result.issues if i.code == INDEMNITY_ON_TABLE]
    assert not notice.blocks


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_sickness_is_integrated_on_the_table_without_a_deduction() -> None:
    """Art. 190 c. 3 (p. 134) with art. 179: ten days from 8 to 17 June 2026.

    Nine working days: the three of carenza whole, 65.10346 x 3 = 195.31, the
    other six at 80%, 65.10346 x 6 x 80% = 312.50, as for a worker on the
    table; the days away earned no percentage, so none is deducted.
    """
    episode = SicknessEpisode(
        "episode", date(2026, 6, 8), date(2026, 6, 17), short_absence_exempt=False
    )

    result = _pay(Decimal(1300), episode)

    assert _of(result, _BASE) == [Decimal("1300.00")]
    assert sorted(_events(result)) == [Decimal("195.31"), Decimal("312.50")]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_scatti_are_paid_on_top_of_the_percentage() -> None:
    """Art. 182 c. 1: hired in June 2015, two scatti of 33.05."""
    result = _pay(period=EmploymentPeriod(date(2015, 6, 1)))

    assert _of(result, _BASE) == [_RECEIVED]
    assert result.period_gross == Decimal("2066.10")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_seasonal_supplement_is_measured_on_the_table() -> None:
    """Art. 98: 8% of 1,692.69, 135.42, beside the 2,000.00 received."""
    season = FixedTerm(
        naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 9, 30)
    )
    result = _pay(contract=season, period=EmploymentPeriod(date(2026, 6, 1)))
    supplement = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]

    assert _of(result, _BASE) == [_RECEIVED]
    assert supplement == [Decimal("135.42")]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("run", "expected"),
    [
        (PayrollRun.thirteenth(2026, 12), "1758.79"),
        (PayrollRun.fourteenth(2026, 6), "1231.15"),
    ],
    ids=["thirteenth", "fourteenth"],
)
def test_the_scatti_are_in_the_extra_months(run: PayrollRun, expected: str) -> None:
    """Arts. 178, 179 c. 1 and 184 c. 1: two scatti in both months."""
    result = _pay(None, run=run, period=EmploymentPeriod(date(2015, 6, 1)))

    assert result.period_gross == Decimal(expected)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("event", "expected"),
    [
        (OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY), "30.68"),
        (HolidayWorkEvent(date(2026, 6, 2), hours=Decimal(8)), "16.36"),
    ],
    ids=["overtime", "holiday"],
)
def test_the_scatti_are_in_the_hour_of_the_premiums(
    event: WorkEvent, expected: str
) -> None:
    """Arts. 126 c. 5, 132 c. 3 and 179 c. 1."""
    result = _pay(_RECEIVED, event, period=EmploymentPeriod(date(2015, 6, 1)))

    assert _events(result) == [Decimal(expected)]
