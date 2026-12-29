"""Federalberghi signed CCNL 47f71f5f3f9e, working-time clauses.

Art. 216, p. 181: "Le ore di lavoro notturno svolto dalle ore ventiquattro
alle ore sei verranno retribuite con la retribuzione oraria maggiorata del
25 per cento" (scan, OCR corrected); night qualifications receive 12%.
Art. 219, p. 181: "Il lavoro straordinario diurno è compensato con la
retribuzione ragguagliata ad ore maggiorata del trenta per cento"
(scan, OCR corrected); night overtime is 60%.
Art. 220, p. 182: "le ore di servizio effettivamente prestate, con la
maggiorazione del venti per cento per lavoro festivo" (scan, OCR corrected).
Overtime of a holiday: art. 219 c. 4 keeps from adding up the two premiums for
the night only, so the 20% of art. 220 goes on top of the 30% or the 60%
(general criterion).  Level 4, ten hours on 15 August 2026, 1,695.69 / 172 =
9.858663: x 1.50 x 10 = 147.88 by day, x 1.80 x 10 = 177.46 by night.  On
4 November art. 128 c. 2 owes no 20%: 9.858663 x 1.30 x 10 = 128.16.  The
same on an ordinary Sunday or on the rest day, x 1.60 at night = 157.74: art.
220 names the holidays of art. 127 alone.  Smaller hotels, 1,688.98 / 172:
127.66 on the rest day.
Art. 127(4), p. 123: a holiday falling on the rest day takes one daily
share, i.e. monthly pay / 26 (scan, OCR corrected).
Art. 187, p. 158: notice bands for A/B are 4, 5, 6 months; level 1 is
2, 3, 4 months; levels 2/3 are 1 month, 45 days, 2 months for service
up to 60, 120, then over 120 months (scan, OCR corrected).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)


def _work() -> CCNLWorkRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    if work is None:
        pytest.fail("missing work rules")
    return work


@pytest.mark.census("turismo-federalberghi")
def test_festive_hours_carry_20_percent_on_top() -> None:
    """Hours actually worked on holidays carry a separate 20% supplement."""
    supplements = _work().time_supplements
    if supplements is None:
        pytest.fail("missing time supplements")
    band = next(b for b in supplements.supplement_bands if b.code == "TUR_FESTIVO")
    assert band.rate.value_at(date(2026, 6, 1)) == Decimal(".20")
    assert band.hours_paid_apart


@pytest.mark.census("turismo-federalberghi")
def test_night_hours_carry_25_percent_or_12_for_night_qualifications() -> None:
    """Night hours from midnight to six carry 25%, 12% for night qualifications."""
    supplements = _work().time_supplements
    if supplements is None:
        pytest.fail("missing time supplements")
    assert {
        b.code: b.rate.value_at(date(2026, 6, 1))
        for b in supplements.supplement_bands
        if b.code in {"TUR_NOTTURNO", "TUR_NOTTURNO_QUALIFICA"}
    } == {"TUR_NOTTURNO": Decimal(".25"), "TUR_NOTTURNO_QUALIFICA": Decimal(".12")}


@pytest.mark.census("turismo-federalberghi")
def test_day_and_night_overtime_carry_30_and_60_percent() -> None:
    """Day overtime carries 30%, night overtime 60%."""
    supplements = _work().time_supplements
    if supplements is None:
        pytest.fail("missing time supplements")
    assert {
        b.code: b.rate.value_at(date(2026, 6, 1))
        for b in supplements.overtime_bands
        if b.code in {"OT_DIURNO", "OT_NOTTURNO"}
    } == {"OT_DIURNO": Decimal(".30"), "OT_NOTTURNO": Decimal(".60")}


@pytest.mark.parametrize(
    ("ccnl", "day", "kind", "due"),
    [
        (MAIN, date(2026, 8, 15), OvertimeKind.HOLIDAY, "147.88"),
        (MAIN, date(2026, 8, 15), OvertimeKind.NIGHT_HOLIDAY, "177.46"),
        (MAIN, date(2026, 11, 4), OvertimeKind.WEEKDAY, "128.16"),
        (SMALL, date(2026, 8, 15), OvertimeKind.HOLIDAY, "147.29"),
        (SMALL, date(2026, 8, 15), OvertimeKind.NIGHT_HOLIDAY, "176.75"),
        (MAIN, date(2026, 8, 9), OvertimeKind.SUNDAY, "128.16"),
        (MAIN, date(2026, 8, 9), OvertimeKind.NIGHT_SUNDAY, "157.74"),
        (MAIN, date(2026, 8, 10), OvertimeKind.REST_DAY, "128.16"),
        (SMALL, date(2026, 8, 10), OvertimeKind.REST_DAY, "127.66"),
        (MAIN, date(2026, 8, 10), OvertimeKind.NIGHT, "157.74"),
        (SMALL, date(2026, 8, 10), OvertimeKind.NIGHT, "157.11"),
    ],
    ids=[
        "turismo-federalberghi-day",
        "turismo-federalberghi-night",
        "turismo-federalberghi-fourth-november",
        "turismo-federalberghi-alberghi-minori-day",
        "turismo-federalberghi-alberghi-minori-night",
        "turismo-federalberghi-sunday",
        "turismo-federalberghi-night-sunday",
        "turismo-federalberghi-rest-day",
        "turismo-federalberghi-alberghi-minori-rest-day",
        "turismo-federalberghi-rest-day-at-night",
        "turismo-federalberghi-alberghi-minori-rest-day-at-night",
    ],
)
def test_overtime_on_a_holiday_adds_its_20_percent(
    ccnl: str, day: date, kind: OvertimeKind, due: str
) -> None:
    """Small hotels, 1,688.98: 9.819651 x 15 = 147.29 and x 18 = 176.75."""
    overtime = OvertimeEvent(day, Decimal(10), kind=kind)
    result = run("regular", day.month, ccnl=ccnl, events=(overtime,))

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.census("turismo-federalberghi")
def test_holiday_on_rest_day_uses_one_twenty_sixth() -> None:
    """A holiday on the rest day pays an additional 1/26 of monthly wages."""
    holidays = _work().sunday_holidays
    if holidays is None:
        pytest.fail("missing holiday rules")
    assert holidays.on_rest_day
    assert holidays.divisor == Decimal(26)


@pytest.mark.census("turismo-federalberghi")
def test_notice_rises_with_seniority_by_level() -> None:
    """Notice for A/B rises 4-6 months; for level 1, 2-4 months."""
    notice = _work().notice
    if notice is None:
        pytest.fail("missing notice")
    assert [
        (b.levels, b.up_to_months, b.months, b.days)
        for b in notice.bands
        if b.levels in {("A", "B"), ("1",), ("2", "3"), ("4", "5")}
        and (b.levels != ("4", "5") or b.up_to_months == 60)
    ] == [
        (("A", "B"), 60, 4, 0),
        (("A", "B"), 120, 5, 0),
        (("A", "B"), None, 6, 0),
        (("1",), 60, 2, 0),
        (("1",), 120, 3, 0),
        (("1",), None, 4, 0),
        (("2", "3"), 60, 1, 0),
        (("2", "3"), 120, 0, 45),
        (("2", "3"), None, 2, 0),
        (("4", "5"), 60, 0, 20),
    ]
