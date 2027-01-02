"""The sugar industry of the Alimentari: pay, hours, sickness, notice and leave.

"Disposizioni specifiche per gli addetti all'industria saccarifera" of the
CCNL of 1 March 2024 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c, PDF pages).
Level 5 from 1 January 2026: minimo 1325.21, contingenza 517.65, EDR 10.33,
IAR 72.27.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import NoticeIndemnityItem
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_ID = "alimentari-federalimentare"
_O, _I, _Q = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_DAY = date(2026, 3, 11)


def _run(
    *events: WorkEvent,
    level: str = "5",
    category: WorkerCategory = _O,
    run: PayrollRun | None = None,
    roles: frozenset[str] = frozenset(),
) -> PeriodResult:
    run = run or PayrollRun.regular(2026, 3)
    return commercio_run(
        *events,
        run=run,
        payment_date=date(2026, run.month, 27),
        ccnl_id=_ID,
        level_code=level,
        category=category,
        roles=roles,
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="saccarifero", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
    )


def _premium(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount for i in result.pay_items if "sugar_production_premium" in i.item_id
    ]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("1S", "70.87"),
        ("1", "61.63"),
        ("2", "50.84"),
        ("3A", "44.68"),
        ("3", "40.06"),
        ("4", "36.98"),
        ("5", "33.90"),
        ("6", "30.81"),
    ],
)
def test_the_fixed_production_premium(level: str, amount: str) -> None:
    """Punto 17, 2), p. 217: "un importo fisso mensile" by level."""
    category = {"1S": _Q, "1": _I, "2": _I, "3A": _I}.get(level, _O)
    assert _premium(_run(level=level, category=category)) == [Decimal(amount)]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    "run",
    [PayrollRun.thirteenth(2026, 12), PayrollRun.fourteenth(2026, 6)],
    ids=["thirteenth", "fourteenth"],
)
def test_the_fixed_premium_is_in_the_extra_months(run: PayrollRun) -> None:
    """Punto 17, 2), p. 217: counted "anche sulla 13° mensilità e sulla Gratifica"."""
    assert _premium(_run(run=run)) == [Decimal("33.90")]


@pytest.mark.census("alimentari-federalimentare")
def test_a_campaign_worker_with_the_sugar_bonus_has_no_fixed_premium() -> None:
    """P. 217: only "ai periodi per i quali non si corrisponde il premio zucchero"."""
    assert _premium(_run(roles=frozenset({"sugar_campaign_bonus_period"}))) == []


@pytest.mark.census("alimentari-federalimentare")
def test_the_fixed_premium_is_in_the_tfr_base() -> None:
    """Punto 23, p. 227, lists the "premio di produzione (numeri 1 e 2 - punto 17)".

    (1325.21 + 517.65 + 10.33 + 72.27 + 33.90) / 13.5 = 145.14, less 0.50% of
    1959, 9.80: 135.34.
    """
    (tfr,) = [i.amount for i in _run().pay_items if i.item_id.startswith("tfr_")]
    assert abs(tfr - Decimal("135.34")) <= Decimal("0.01")


@pytest.mark.census("alimentari-federalimentare")
def test_a_sugar_quadro_keeps_the_function_allowance() -> None:
    """Art. 26: the 100.00 of the quadri stays beside the 70.87 of level 1S."""
    result = _run(level="1S", category=_Q)
    assert _premium(result) == [Decimal("70.87")]
    assert [
        i.amount for i in result.pay_items if "IND_FUNZIONE_QUADRO" in i.item_id
    ] == [Decimal("100.00")]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(
            OvertimeEvent(
                _DAY,
                hours=Decimal(8),
                kind=OvertimeKind.WEEKDAY,
                in_periodic_shift=False,
            ),
            "120.80",
            id="a-overtime",
        ),
        pytest.param(
            OvertimeEvent(
                _DAY,
                hours=Decimal(8),
                kind=OvertimeKind.WEEKDAY,
                in_periodic_shift=True,
            ),
            "129.43",
            id="a-and-d-overtime-in-a-day-shift",
        ),
        pytest.param(
            OvertimeEvent(
                _DAY,
                hours=Decimal(8),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=False,
            ),
            "138.06",
            id="g-night-overtime",
        ),
        pytest.param(
            OvertimeEvent(
                _DAY,
                hours=Decimal(8),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=True,
                weekly_hours_before=Decimal(40),
            ),
            "146.69",
            id="a-and-d-overtime-in-a-night-shift",
        ),
        pytest.param(
            OvertimeEvent(
                _DAY,
                hours=Decimal(8),
                kind=OvertimeKind.NIGHT,
                in_periodic_shift=True,
                weekly_hours_before=Decimal(48),
            ),
            "138.06",
            id="g-night-shift-past-48-hours",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY),
            "8.63",
            id="d-day-shift",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            "25.89",
            id="d-night-shift",
        ),
    ],
)
def test_the_hours_over_the_divisor_174(event: WorkEvent, amount: str) -> None:
    """Punto 10, pp. 196-197: premiums on the normal monthly pay over 174.

    (1325.21 + 517.65 + 33.90) / 174 = 10.78598 an hour; eight hours are
    86.2878: times 1.40, 1.50 (40% and the 10% of the shift) and 1.60 for the
    overtime, 10% and 30% for the shifts.  "Tali maggiorazioni si cumulano con
    quella del 40%" up to the 48th hour: 40% and the 30% of the night shift are
    1.70, then the 60% of letter g) alone.
    """
    result = _run(event)
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(amount)
    ]


def _own(category: WorkerCategory) -> CCNLWorkRules:
    ccnl, unknown = with_subsector(load_ccnl(_ID), "saccarifero", category)
    assert not unknown
    assert ccnl.work_rules is not None
    return ccnl.work_rules


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("category", [_O, _I])
def test_the_printed_rates(category: WorkerCategory) -> None:
    """Punto 10, letters a) to g) and l), pp. 196-197, the same for every category."""
    supplements = _own(category).time_supplements
    assert supplements is not None
    assert {
        (str(k), b.shift_workers, b.hour_threshold_per_week): str(
            b.rate.periods[-1].value
        )
        for b in supplements.overtime_bands
        for k in b.applies_to_kinds
    } == {
        ("weekday", True, None): "0.50",
        ("weekday", False, None): "0.40",
        ("weekday", False, Decimal(48)): "0.50",
        ("night", True, None): "0.70",
        ("night", False, None): "0.60",
        ("night", True, Decimal(48)): "0.60",
        ("holiday", None, None): "0.60",
        ("night_holiday", None, None): "0.60",
    }
    assert {
        b.work.value: str(b.rate.periods[-1].value)
        for b in supplements.supplement_bands
    } == {
        "rest_day": "0.60",
        "holiday": "0.60",
        "night": "0.60",
        "night_holiday": "0.60",
        "day_shift": "0.10",
        "night_shift": "0.30",
        "sunday": "0.10",
    }


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("months", "earlier_days", "rate"),
    [
        (48, 10, 1),
        (72, 190, 1),
        (72, 243, 0),
        (132, 243, 1),
        (132, 300, 1),
    ],
    ids=["4y", "6y-day-191", "6y-past-8-months", "11y-day-244", "11y-day-301"],
)
def test_the_sickness_pay_of_the_clerks(
    months: int, earlier_days: int, rate: int
) -> None:
    """Note 31, p. 209: the full normal pay for 6, 8 or 12 months, never half.

    8 months are two thirds of the 365 days of the year, 243.
    """
    sick = _own(_I).sickness_rules_by_category[_I]
    assert sick.cumulation is not None
    new = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))
    last = date(2026, 1, 2)
    earlier = SicknessEpisode(
        "earlier", date.fromordinal(last.toordinal() - earlier_days + 1), last
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(months, new.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, new, (earlier,), worker)
    day = treatment.day(1, new.started_on)
    assert (day.rate, day.beyond_comporto) == (Decimal(rate), False)


@pytest.mark.census("alimentari-federalimentare")
def test_an_operaio_who_resigns_gives_half_of_the_notice() -> None:
    """Punto 22, III, p. 226: 12 and 20 days, 6 and 10 "se [...] dal lavoratore"."""
    notice = _own(_O).notice
    assert notice is not None
    found = [
        (tuple(str(c) for c in b.causes), b.up_to_months, b.days, str(b.starts))
        for b in notice.bands
        if b.categories == (_O,)
    ]
    assert sorted(found, key=str) == sorted(
        [
            (("dismissal",), 48, 12, "same_day"),
            (("dismissal",), None, 20, "same_day"),
            (("resignation",), 48, 6, "same_day"),
            (("resignation",), None, 10, "same_day"),
        ],
        key=str,
    )


@pytest.mark.census("alimentari-federalimentare")
def test_the_ferie_and_the_paid_rests() -> None:
    """P. 203: 22 days to three years, then 25; p. 198: 32 h, and 76 h, 80 in 2027."""
    leave = _own(_O).leave_rules
    assert leave is not None
    assert [(t.service_months_min, t.annual_days) for t in leave.entitlement_tiers] == [
        (0, Decimal(22)),
        (36, Decimal(25)),
    ]
    assert [
        (
            p.bucket,
            [h.hours for h in p.annual_hours],
            [(e.hours, e.valid_from) for e in p.extra_hours],
        )
        for p in leave.permits
    ] == [
        ("ex_festivita", [Decimal(32)], []),
        ("rol", [Decimal(76)], [(Decimal(4), date(2027, 1, 1))]),
    ]


_JUNE = PayrollRun.fourteenth(2026, 6)


def _paid(result: PeriodResult, run: str) -> dict[str, Decimal]:
    found = {
        i.item_id.removesuffix(f"_{run}").removeprefix("allowance_"): i.amount
        for i in result.pay_items
        if i.item_id.endswith(f"_{run}")
    }
    return {
        k: v for k, v in found.items() if not k.startswith(("inps", "irpef", "tfr"))
    }


@pytest.mark.census("alimentari-federalimentare")
def test_the_quattordicesima_is_226_hours_of_normal_pay() -> None:
    """Punto 16, p. 215: "226 ore di retribuzione normale", an hour being 1/174.

    1325.21 x 226 / 174 = 1721.25 and 517.65 x 226 / 174 = 672.35; the IAR is no
    part of the normal pay (p. 212) and the fixed premium stays "nel limite
    mensile di 174 ore": 72.27 and 33.90.  2499.77, 550.74 over one month.
    """
    result = _run(run=_JUNE)

    assert _paid(result, "2026-06-fourteenth") == {
        "base_salary": Decimal("1721.25"),
        "CONTINGENZA": Decimal("672.35"),
        "IAR": Decimal("72.27"),
        "sugar_production_premium": Decimal("33.90"),
    }
    assert result.period_gross == Decimal("2499.77")


@pytest.mark.census("alimentari-federalimentare")
def test_the_226_hours_hold_the_steps_and_the_merit_increases() -> None:
    """P. 212: the pay "di fatto" is the minimo, the "aumenti di merito" and steps.

    One step of level 5, 24.59 x 226 / 174 = 31.94; a merit increase of 100.00,
    129.89.
    """
    hired = date(2023, 7, 1)
    result = commercio_run(
        run=_JUNE,
        payment_date=date(2026, 6, 27),
        ccnl_id=_ID,
        level_code="5",
        category=_O,
        individual_elements=(IndividualElement("merit", Decimal(100)),),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="saccarifero", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    paid = _paid(result, "2026-06-fourteenth")
    assert paid["seniority"] == Decimal("31.94")
    assert paid["merit"] == Decimal("129.89")


@pytest.mark.census("alimentari-federalimentare")
def test_an_end_pays_the_twelfths_and_the_notice_on_the_226_hours() -> None:
    """P. 215: twelfths "1° luglio - 30 giugno"; p. 226, 12 days of notice.

    Hired on 1 July 2025 and dismissed on 31 March 2026: 9 / 12 of 2499.77 =
    1874.83.  The notice is measured on the year (art. 2121 c.c.): the month is
    1959.36 with the EDR, the year 13 x 1959.36 + 2499.77 = 27971.45.  The 12 days
    of an operaio run "dal giorno della comunicazione", 31 March, the last day
    worked: 11 are left, 11 / 360 of the year, 854.68.
    """
    hired, ended = date(2025, 7, 1), date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(ended),
        payment_date=ended,
        ccnl_id=_ID,
        level_code="5",
        category=_O,
        employer=EmployerProfile(
            headcount=Headcount(50), subsector="saccarifero", second_level_premium=True
        ),
        employment_period=EmploymentPeriod(
            hired, ended, TerminationCause.DISMISSAL, just_cause=False
        ),
    )
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("extra_month_fourteenth")
    ] == [Decimal("1874.83")]
    assert [
        i.amount for i in result.pay_items if isinstance(i, NoticeIndemnityItem)
    ] == [Decimal("854.68")]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("subsector", [None, "carni"])
def test_the_sugar_role_outside_the_sugar_industry_is_refused(
    subsector: str | None,
) -> None:
    """P. 192: the clause is of "gli addetti all'industria saccarifera" alone."""
    with pytest.raises(InvalidInputError, match="is of the sub-sector 'saccarifero'"):
        commercio_run(
            ccnl_id=_ID,
            level_code="5",
            category=_O,
            roles=frozenset({"sugar_industry"}),
            employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
        )
