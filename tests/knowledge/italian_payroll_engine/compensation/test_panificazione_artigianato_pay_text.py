"""Artisan bakeries and food crafts: elements on the retribuzione tabellare, duties.

Signed text of 6 June 2024, Part I, PDF pages of the FLAI print.

- Art. 40 (p. 95): "una particolare indennità mensile pari al 7% della retribuzione
  tabellare".
- Art. 58 (p. 118): seasonal apprentices, "60,00 euro lordi mensili".
- Art. 35 (p. 82): "differenza fra il minimo contrattuale percepito e quello della
  predetta categoria superiore".
- Art. 10 (p. 36): "l'1% della retribuzione tabellare nazionale".
- Art. 53 (p. 104): "multa fino ad un massimo di tre ore di retribuzione".
- Art. 41 (p. 95): the hours of travel "con la normale retribuzione fino ad un
  massimo di otto ore".
- Art. 66 (p. 131): the pension fund, 1% and 1% "con riferimento alla retribuzione
  tabellare"; art. 59 bis (p. 123): availability, 30% of the tabellare and of the
  rateo of the thirteenth.
- Art. 52 (p. 104): a damage "non potranno superare il 10% della retribuzione
  mensile".
- Art. 32 (p. 72): una tantum of 160 euro, 80 with June and 80 with September 2024,
  apprentices 70%, to the staff in service on 6 June 2024.

May 2026: tabellare (art. 32) and indennità speciale (art. 33) of A2, 1,843.54 and
82.63; B2, 1,703.08 and 76.44; B3, 1,603.43 and 72.56.  Food level 4: 1,741.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.events import (
    DisciplinaryFineEvent,
    IntermittentAvailabilityEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    DamageClaim,
    DamagedThing,
    EmploymentPeriod,
    HigherDuties,
    PensionFundEnrolment,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    PriorYearTaxFacts,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_CCNL = "panificazione-artigianato-confartigianato"
_FOOD = "alimentazione"


def _may(
    level: str,
    *events: WorkEvent,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    return run(
        "regular",
        5,
        ccnl=_CCNL,
        hired=date(2026, 1, 1),
        events=events,
        employment={"level_code": level, "category": WorkerCategory.OPERAIO} | worker,
        employer={"subsector": _FOOD if level == "4" else None},
    )


@pytest.mark.parametrize(
    ("level", "role", "worker", "allowance", "amount"),
    [
        pytest.param(
            "B2", "maneggio_denaro", {}, "MANEGGIO", "119.22", id="cash-bakery"
        ),
        pytest.param("4", "maneggio_denaro", {}, "MANEGGIO", "121.93", id="cash-food"),
        pytest.param(
            "A3",
            "apprendista_stagionale",
            {"contract_type": Apprentice(2, programme_months=48)},
            "INDENNITA_APPRENDISTI",
            "60.00",
            id="seasonal-apprentice",
        ),
    ],
)
def test_the_elements_of_a_role(
    level: str, role: str, worker: dict[str, Any], allowance: str, amount: str
) -> None:
    """7% of 1,703.08 and of 1,741.84; 60.00 whole, not at the 70% of the pay."""
    with_role = _may(level, roles=frozenset({role}), **worker)
    without = _may(level, roles=frozenset(), **worker)

    assert amounts(with_role, f"allowance_{allowance}") == [Decimal(amount)]
    assert with_role.period_gross - without.period_gross == Decimal(amount)


def test_higher_duties_pay_the_difference() -> None:
    """B3 on B2 from 4 to 29 May, 23 of 26 days: 103.53 x 23 / 26 = 91.58."""
    duties = (HigherDuties("B2", date(2026, 5, 4), date(2026, 5, 29)),)

    assert amounts(_may("B3", higher_duties=duties), "allowance_HIGHER_DUTIES") == [
        Decimal("91.58")
    ]


@pytest.mark.parametrize(
    ("level", "dues"),
    [pytest.param("A2", "18.44", id="bakery"), pytest.param("4", "17.42", id="food")],
)
def test_the_union_dues(level: str, dues: str) -> None:
    """1% of 1,843.54, the indennità speciale left out, and of 1,741.84."""
    member = _may(level, union_dues_from=date(2026, 1, 1))

    assert amounts(member, "union_dues") == [Decimal(dues)]


def test_a_fine_stops_at_three_hours() -> None:
    """A2: 1,926.17 / 173 x 3 = 33.40, also for a fine of 40.00."""
    for fine in ("33.40", "40.00"):
        event = DisciplinaryFineEvent(
            date(2026, 5, 5), Decimal(fine), unjustified_absence=False
        )
        assert amounts(_may("A2", event), "disciplinary_fine") == [Decimal("33.40")]


def test_travel_hours_stop_at_eight() -> None:
    """B2, ten hours in a day: 8 x 1,779.52 / 173 = 82.29."""
    travel = TravelAllowanceEvent(
        event_date=date(2026, 5, 5),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        travel_hours=Decimal(10),
    )

    assert sum(amounts(_may("B2", travel), "2026-05-regular_evt0")) == Decimal("82.29")


@pytest.mark.parametrize(
    ("level", "worker", "share"),
    [
        pytest.param("4", {}, "17.42", id="food"),
        pytest.param("A2", {}, "18.44", id="bakery"),
        pytest.param(
            "B2",
            {
                "weekly_hours": WeeklyHours(Decimal(30)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
            "12.77",
            id="part-time",
        ),
        pytest.param(
            "A3",
            {"contract_type": Apprentice(2, programme_months=48)},
            "11.82",
            id="apprentice",
        ),
    ],
)
def test_the_supplementary_pension(
    level: str, worker: dict[str, Any], share: str
) -> None:
    """1% of 1,741.84, of 1,843.54, of 75% of 1,703.08, of 70% of 1,688.09."""
    enrolled = PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True)
    result = _may(level, pension_fund=enrolled, **worker)

    assert amounts(result, "pension_fund_employee") == [Decimal(share)]
    assert amounts(result, "pension_fund_employer") == [Decimal(share)]


def test_the_availability_of_an_intermittent_worker() -> None:
    """Food level 4, a month: 30% of 1,741.84 x 13 / 12 = 566.10."""
    available = IntermittentAvailabilityEvent(date(2026, 5, 5), Decimal(1))

    assert sum(amounts(_may("4", available), "2026-05-regular_evt0")) == Decimal(
        "566.10"
    )


def test_a_damage_is_taken_ten_percent_a_month() -> None:
    """A2, a loss of 300.00: 10% of 1,926.17 = 192.62 in the month."""
    claim = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 1, 1),
        date(2026, 1, 1),
        Decimal(300),
        damage=DamageClaim(DamagedThing.OTHER, gross_fault=False),
    )
    result = _may("A2", personal_withholdings=(claim,))

    assert amounts(result, "personal_withholding_damage") == [Decimal("192.62")]


@pytest.mark.parametrize(
    ("month", "hired", "facts", "paid"),
    [
        pytest.param(6, date(2022, 1, 1), {}, "80.00", id="june"),
        pytest.param(9, date(2022, 1, 1), {}, "80.00", id="september"),
        pytest.param(7, date(2022, 1, 1), {}, "0", id="july"),
        pytest.param(
            6,
            date(2022, 1, 1),
            {"contract_type": Apprentice(months_elapsed=29)},
            "56.00",
            id="apprentice",
        ),
        pytest.param(6, date(2023, 10, 1), {}, "32.00", id="hired-in-the-period"),
        pytest.param(6, date(2024, 4, 1), {}, "0", id="hired-after"),
        pytest.param(
            6,
            date(2022, 1, 1),
            {"una_tantum_advance": Decimal(50)},
            "30.00",
            id="advances",
        ),
    ],
)
def test_the_una_tantum_of_2024(
    month: int, hired: date, facts: dict[str, Any], paid: str
) -> None:
    """80.00 a payment: 70% is 56.00; 6 of 15 months 32.00; 50.00 already paid, 30.00.

    The rule is read alone: the bundle has no tax tables of 2024.
    """
    request: dict[str, Any] = {
        "period_id": PeriodId(year=2024, month=month),
        "payment_date": date(2024, month, 27),
        "level_code": "A2",
        "employment_period": EmploymentPeriod(hired),
        "opening_state": PeriodState.zero(),
        "weekly_hours": None,
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        "contract_type": Permanent(),
        "category": None,
        "prior_year": PriorYearTaxFacts(),
        "una_tantum_reduced_months": None,
        "una_tantum_advance": None,
        "employer": SimpleNamespace(subsector=None),
    }
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", SimpleNamespace(**{**request, **facts})),
        load_ccnl(_CCNL),
        RunKind.REGULAR,
    )

    assert sum(e.amount for e in events) == Decimal(paid)
    assert all(not e.in_tfr_base for e in events)


@pytest.mark.parametrize(
    ("kind", "month", "hired", "share"),
    [
        pytest.param("regular", 5, date(2026, 5, 18), "8.51", id="hired-in-month"),
        pytest.param("thirteenth", 12, date(2026, 5, 1), "12.29", id="thirteenth"),
    ],
)
def test_the_supplementary_pension_of_a_part_of_the_pay(
    kind: RunKind, month: int, hired: date, share: str
) -> None:
    """A2, 1% of 1,843.54 for 12 days of 26, and for eight twelfths."""
    enrolled = PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True)
    result = run(
        kind,
        month,
        ccnl="panificazione-artigianato-confartigianato",
        hired=hired,
        employment={
            "level_code": "A2",
            "category": WorkerCategory.OPERAIO,
            "pension_fund": enrolled,
        },
    )

    assert amounts(result, "pension_fund_employee") == [Decimal(share)]
    assert amounts(result, "pension_fund_employer") == [Decimal(share)]
