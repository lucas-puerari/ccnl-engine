"""The oil and margarine industry of the Alimentari: ten levels of its own.

"Disposizioni specifiche per gli addetti all'industria olearia e margariniera"
of the CCNL of 1 March 2024 (sha256
11792ad3df71999684bae85fea8aaf1e3d492d477043eecc78545b5f41db842c, PDF pages)
and the tables of Allegato 52, read on the image of pp. 453 and 455.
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
    Apprentice,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_ID = "alimentari-federalimentare"
_OIL = "olio_margarina"
_O, _I, _Q = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_DAY = date(2026, 3, 11)

#: Level: the minimi from 1/9/24, 1/1/25, 1/1/26 and 1/1/27, the IAR from
#: 1/12/23 and 1/9/27 (Allegato 52, all. 1, p. 453), the element of Art. 51 bis
#: to 2026 and from 2027 (all. 3, p. 455), the contingenza (Art. 52, p. 121) and
#: the seniority step (p. 280).
_TABLE = {
    "OL1": "2424.65 2519.00 2613.35 2674.68 141.53 158.83 47.17 70.76 535.00 32.12",
    "OL2": "2257.67 2345.50 2433.33 2490.42 131.74 147.84 43.91 65.87 532.82 29.81",
    "OL3": "2033.43 2112.56 2191.69 2243.12 118.70 133.21 39.57 59.35 528.65 26.64",
    "OL4": "1795.84 1865.84 1935.84 1981.34 105.00 117.83 35.00 52.50 524.32 22.72",
    "OL5": "1642.54 1706.45 1770.36 1811.90 95.87 107.59 31.96 47.94 521.62 21.96",
    "OL6": "1517.18 1576.31 1635.44 1673.87 88.69 99.53 29.57 44.35 519.47 21.15",
    "OL7": "1384.90 1438.81 1492.72 1527.76 80.87 90.75 26.96 40.44 517.21 19.18",
    "OL8": "1307.36 1358.23 1409.10 1442.16 76.30 85.63 25.43 38.15 516.00 18.80",
    "OL9": "1229.01 1276.84 1324.67 1355.76 71.74 80.51 23.91 35.87 515.15 18.05",
    "OL10": "1116.51 1159.99 1203.47 1231.73 65.21 73.18 21.74 32.61 513.13 15.68",
}


def _run(
    *events: WorkEvent,
    level: str = "OL7",
    category: WorkerCategory = _O,
    month: int = 3,
    subsector: str = _OIL,
    contract: Permanent | Apprentice | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        ccnl_id=_ID,
        level_code=level,
        category=category,
        contract_type=contract or Permanent(),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector=subsector, second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("code", _TABLE)
def test_the_printed_amounts(code: str) -> None:
    """Pp. 121, 280, 453 and 455, cell by cell."""
    ccnl = load_ccnl(_ID)
    (level,) = (lv for lv in ccnl.levels if lv.code == code)
    monthly = {a.code: a.monthly for a in level.fixed_allowances}
    series = [
        level.base_salary,
        monthly["IAR"],
        monthly["MANCATA_CONTRATTAZIONE"],
        monthly["CONTINGENZA"],
        ccnl.parameters.seniority_increments_by_subsector[_OIL].amount_by_level[code],
    ]
    assert " ".join(str(p.value) for s in series for p in s.periods) == _TABLE[code]
    assert [str(p.valid_from) for p in level.base_salary.periods] == [
        "2024-09-01",
        "2025-01-01",
        "2026-01-01",
        "2027-01-01",
    ]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("level", "category", "gross"),
    [("OL7", _O, "2101.13"), ("OL1", _Q, "3442.21"), ("OL2", _Q, "3230.72")],
)
def test_a_month_of_2026(level: str, category: WorkerCategory, gross: str) -> None:
    """Minimo, contingenza, EDR and IAR, and the element of the quadri (p. 277).

    OL7 1492.72 + 517.21 + 10.33 + 80.87 = 2101.13; OL1 2613.35 + 535.00 +
    10.33 + 141.53 + 142.00 = 3442.21; OL2 2433.33 + 532.82 + 10.33 + 131.74 +
    122.50 = 3230.72.
    """
    assert _run(level=level, category=category).period_gross == Decimal(gross)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(("level", "subsector"), [("3", _OIL), ("OL7", "carni")])
def test_the_two_scales_do_not_mix(level: str, subsector: str) -> None:
    """P. 249: the oil section replaces Art. 26 with "un'unica scala" of its own."""
    with pytest.raises(InvalidInputError, match="sub-sector"):
        _run(level=level, subsector=subsector)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("event", "amount"),
    [
        pytest.param(
            OvertimeEvent(_DAY, hours=Decimal(8), kind=OvertimeKind.WEEKDAY),
            "110.26",
            id="to-the-48th-hour-20",
        ),
        pytest.param(
            OvertimeEvent(_DAY, hours=Decimal(8), kind=OvertimeKind.NIGHT),
            "119.45",
            id="night-operai-30",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.DAY),
            "3.68",
            id="day-shift-4",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            "31.24",
            id="night-shift-34",
        ),
        pytest.param(
            ShiftWorkEvent(
                _DAY,
                hours=Decimal(8),
                kind=ShiftKind.NIGHT,
                service="continuous_seven_day_rotation",
            ),
            "42.27",
            id="night-shift-continuous-46",
        ),
    ],
)
def test_the_hours_over_the_divisor_175(event: WorkEvent, amount: str) -> None:
    """Oil point 9(5), p. 269: "intero arco settimanale di 7 giorni 46%".

    Point 16, p. 275: (1492.72 + 517.21) x 8/175 = 91.8825 for eight hours.
    The ordinary 34% pays EUR 31.24; the continuous 46% pays EUR 42.27.
    """
    assert [i.amount for i in _run(event).pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(amount)
    ]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(("category", "night"), [(_O, "0.30"), (_I, "0.50")])
def test_the_printed_rates(category: WorkerCategory, night: str) -> None:
    """Punto 9, pp. 269-270: the greater premium absorbs the smaller one."""
    ccnl, unknown = with_subsector(load_ccnl(_ID), _OIL, category)
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    assert {
        (str(k), str(b.hour_threshold_per_week)): str(b.rate.periods[-1].value)
        for b in supplements.overtime_bands
        for k in b.applies_to_kinds
    } == {
        ("weekday", "None"): "0.20",
        ("weekday", "48"): "0.25",
        ("weekday", "49"): "0.35",
        ("night", "None"): night,
        ("night", "48"): "0.60",
        ("night", "49"): "0.75",
        ("holiday", "None"): "0.50",
        ("holiday", "48"): "0.70",
    }
    assert {
        (b.work.value, b.service): str(b.rate.periods[-1].value)
        for b in supplements.supplement_bands
    } == {
        ("holiday", None): "0.50",
        ("night", None): night,
        ("day_shift", None): "0.04",
        ("night_shift", None): "0.34",
        ("night_shift", "continuous_seven_day_rotation"): "0.46",
        ("sunday", None): "0.30",
    }


@pytest.mark.census("alimentari-federalimentare")
def test_a_holiday_on_a_sunday_is_a_twenty_fifth() -> None:
    """Pp. 272 and 276: 2 x (1492.72 + 517.21) / 25 = 160.79 on 1 November 2026."""
    assert [
        i.amount
        for i in _run(month=11).pay_items
        if i.item_id.startswith("sunday_holiday")
    ] == [Decimal("160.79")]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("former_months", "days", "amount"),
    [(48, "120", "13293.62"), (0, "150", "16617.02"), (None, None, None)],
    ids=["half-credit", "no-former-service", "history-unknown"],
)
def test_notice_credits_half_the_former_operaio_service(
    former_months: int | None, days: str | None, amount: str | None
) -> None:
    """Oil point 7(b), p. 261: "per il 50% ... agli effetti ... del preavviso".

    Four years as an operaio plus four as a clerk count as six years. Point 27,
    p. 285: OL3 has 120 rather than 150 days. With no recognised pay-step service
    in this fixture, 2,191.69 + 528.65 + 118.70 + 10.33 = 2,849.37. The EDR is
    absent from the fourteenth: (2,849.37 x 14 - 10.33) x 120/360 = 13,293.62.
    """
    ended = date(2026, 3, 31)
    hired = date(2018, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(ended),
        payment_date=ended,
        ccnl_id=_ID,
        level_code="OL3",
        category=_I,
        employer=EmployerProfile(
            headcount=Headcount(50), subsector=_OIL, second_level_premium=True
        ),
        employment_period=EmploymentPeriod(
            hired, ended, TerminationCause.DISMISSAL, False
        ),
        seniority=SeniorityFact(
            96,
            ended,
            SenioritySource.EMPLOYER_RECORDS,
            operaio_months=former_months,
            step_months_adjustment=-96,
        ),
    )
    assert result.period_gross >= Decimal("2849.37")
    decisions = [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    items = [i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"]
    if amount is None:
        assert not decisions
        assert not items
        assert any(i.code == "notice_former_service_unknown" for i in result.issues)
    else:
        assert [d.inputs["unworked_days"] for d in decisions] == [days]
        assert items == [Decimal(amount)]


@pytest.mark.census("alimentari-federalimentare")
def test_the_notice_table() -> None:
    """P. 286: days by level under 3 years, 3 to 7 and over 7; half on resignation."""
    ccnl, _ = with_subsector(load_ccnl(_ID), _OIL, _I)
    assert ccnl.work_rules is not None
    notice = ccnl.work_rules.notice
    assert notice is not None
    found: dict[tuple[str, str], list[int | None]] = {}
    for band in notice.bands:
        if _I in band.categories:
            for level in band.levels:
                for cause in band.causes:
                    found.setdefault((level, str(cause)), []).append(band.days)
    table = (
        dict.fromkeys(("OL1", "OL2", "OL3"), ((90, 120, 150), (45, 60, 75)))
        | dict.fromkeys(("OL4", "OL5"), ((40, 60, 90), (20, 30, 45)))
        | {"OL6": ((30, 45, 60), (15, 22, 30))}
        | dict.fromkeys(("OL7", "OL8", "OL9", "OL10"), ((20, 40, 50), (10, 20, 25)))
    )
    for code, (dismissal, resignation) in table.items():
        assert tuple(found[code, "dismissal"]) == dismissal, code
        assert tuple(found[code, "resignation"]) == resignation, code


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("months", "gross"),
    [(2, "1921.89"), (6, "2011.73"), (20, "2101.13")],
    ids=["first-period-ol9", "second-period-ol8", "third-period-ol7"],
)
def test_an_apprentice_climbs_to_level_7(months: int, gross: str) -> None:
    """P. 246: level 7, periods of 6, 14 and 16 months; Art. 21, p. 52: the levels.

    OL9 1324.67 + 515.15 + 10.33 + 71.74 = 1921.89; OL8 1409.10 + 516.00 +
    10.33 + 76.30 = 2011.73; OL7 2101.13.
    """
    apprentice = Apprentice(
        months, training_ends_on=date(2028, 12, 31), hired_on_unemployment_benefit=False
    )
    assert _run(contract=apprentice).period_gross == Decimal(gross)


@pytest.mark.census("alimentari-federalimentare")
def test_the_notice_of_the_intermedi_and_operai() -> None:
    """P. 286, II: levels 5 and 7, 4 and 7 years; p. 150, III: 12 and 20 days."""
    rules = load_ccnl(_ID).work_rules
    assert rules is not None
    notice = rules.subsector_rules[_OIL].notice
    assert notice is not None
    assert [
        (b.levels, b.up_to_months, b.days)
        for b in notice.bands
        if b.roles == ("intermedio",)
    ] == [
        (("OL5",), 48, 30),
        (("OL5",), 84, 55),
        (("OL5",), None, 70),
        (("OL7",), 48, 15),
        (("OL7",), 84, 30),
        (("OL7",), None, 45),
    ]
    assert [(b.up_to_months, b.days) for b in notice.bands if _O in b.categories] == [
        (48, 12),
        (None, 20),
    ]


@pytest.mark.census("alimentari-federalimentare")
def test_the_cash_handling_of_a_clerk() -> None:
    """Art. 56, p. 126, which the oil rules leave: 7% of 1492.72 + 517.21."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="OL7",
        category=_I,
        roles=frozenset({"maneggio_denaro"}),
        employer=EmployerProfile(
            headcount=Headcount(50), subsector=_OIL, second_level_premium=True
        ),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [i.amount for i in result.pay_items if "MANEGGIO_DENARO" in i.item_id] == [
        Decimal("140.70")
    ]


def _oil(headcount: int, **worker: object) -> PeriodResult:
    return commercio_run(
        ccnl_id=_ID,
        level_code="OL7",
        category=_O,
        employer=EmployerProfile(
            headcount=Headcount(headcount), subsector=_OIL, second_level_premium=True
        ),
        **worker,  # type: ignore[arg-type]
    )


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("headcount", "gross"),
    [(10, "731.77"), (11, "1045.41"), (40, "1045.41"), (41, "2090.80")],
)
def test_the_quattordicesima_follows_the_size_of_the_firm(
    headcount: int, gross: str
) -> None:
    """Punto 19, p. 281: 35% "fino a 10 dipendenti", 50% "da 11 a 40", then 100%.

    1492.72 + 517.21 + 80.87 = 2090.80.  35%, to the cent by element: 522.45 +
    181.02 + 28.30 = 731.77; 50%: 746.36 + 258.61 + 40.44 = 1045.41.
    """
    result = _oil(
        headcount,
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 27),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
    )
    assert result.period_gross == Decimal(gross)
    (notice,) = [i for i in result.issues if i.code == "fourteenth_by_headcount"]
    assert not notice.blocks


@pytest.mark.census("alimentari-federalimentare")
def test_the_twelfths_of_the_quattordicesima_follow_the_size() -> None:
    """P. 281: January to March 2026 in a firm of 10, 3 / 12 of 35% of 2090.80.

    2090.80 x 0.35 x 0.25 = 182.95; the tredicesima is whole, 3 / 12 of 2101.13
    = 525.28.
    """
    result = _oil(
        10,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("extra_month_")
    ] == [Decimal("525.28"), Decimal("182.95")]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("subsector", [None, "carni", _OIL])
def test_the_oil_role_on_the_general_scale_is_refused(subsector: str | None) -> None:
    """P. 249: "un'unica scala" of ten categories, which the message names."""
    with pytest.raises(InvalidInputError, match=r"'OL1', 'OL2', .*'OL10'"):
        commercio_run(
            ccnl_id=_ID,
            level_code="3",
            category=_O,
            roles=frozenset({"oil_industry"}),
            employer=EmployerProfile(headcount=Headcount(50), subsector=subsector),
        )


@pytest.mark.census("alimentari-federalimentare")
def test_the_increases_are_those_of_the_general_table_on_138() -> None:
    """Point 17, p. 277: the increases of the CCNL "sul parametro 138".

    The general table (p. 116) raises the 230 points of level 1S by 100.73,
    100.73 and 65.47: 60, 60 and 39 on 137 points.  The same sums on 138 points
    give every scanned increase of p. 453, to the cent.  So do the 11 euro of the
    IAR (p. 278) and the 15 of Art. 51 bis (p. 119: 25.18 at level 1S).
    """
    points = (217, 202, 182, 161, 147, 136, 124, 117, 110, 100)
    cent = Decimal("0.01")
    levels = {lv.code: lv.base_salary for lv in load_ccnl(_ID).levels}
    general = [p.value for p in levels["1S"].periods][1:]
    sums = (Decimal(60), Decimal(60), Decimal(39))
    for before, after, euro in zip(general, general[1:], sums, strict=False):
        assert before is not None
        assert after is not None
        assert abs(after - before - euro * 230 / 137) <= cent
    for code, point in zip(_TABLE, points, strict=True):
        minimi = [Decimal(v) for v in _TABLE[code].split()[:4]]
        for before, after, euro in zip(minimi, minimi[1:], sums, strict=False):
            assert abs(after - before - euro * point / 138) <= cent
        iar, iar_2027, element, element_2027 = map(Decimal, _TABLE[code].split()[4:8])
        assert abs(iar_2027 - iar - Decimal(11) * point / 138) <= cent
        assert abs(element_2027 - element - Decimal(15) * point / 138) <= cent
