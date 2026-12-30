"""Covered monthly pay keeps its calendar, schedule and allowance boundaries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    WorkPattern,
)
from tests.integration.italian_payroll_engine.api.test_partial_month_proration import (
    _base_salary,
    _employment,
    _run,
)


@pytest.mark.parametrize(
    ("period", "expected"),
    [
        (EmploymentPeriod(date(2026, 2, 2)), "1773.41"),
        (EmploymentPeriod(date(2025, 1, 1), date(2026, 2, 27)), "1651.10"),
    ],
)
def test_thirtieths_keep_the_calendar_at_both_ends(
    period: EmploymentPeriod, expected: str
) -> None:
    """From Feb 2: 1834.56 x 29/30; through Feb 27: 1834.56 x 27/30."""
    worker = _employment(period, ccnl="funzioni-centrali-aran", level="ASSISTENTI")
    assert _base_salary(_run(2, worker)) == ("pay_chain_prorated", Decimal(expected))


@pytest.mark.parametrize("explicit", [False, True])
def test_a_rota_needs_weekday_hours_to_cover_the_schedule(explicit: bool) -> None:
    """Feb 2: the old 1418.88 x 24/26 gives 1309.74; explicit Mon-Fri gives 1418.88."""
    worker = _employment(
        EmploymentPeriod(date(2026, 2, 2)), ccnl="vigilanza-privata-assiv", level="4"
    )
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0))))
    result = _run(
        2,
        replace(worker, rota=Rota.FIVE_ONE, work_pattern=pattern if explicit else None),
    )
    assert _base_salary(result)[1] == Decimal("1418.88" if explicit else "1309.74")
    assert not any(i.fact == "full_time_week_days" for i in result.issues)


@pytest.mark.parametrize(
    ("ccnl", "level", "hire", "expected"),
    [
        ("autoscuole-unasca", "4", date(2026, 5, 4), "1509.81"),
        ("logistica-trasporto-confetra", "3", date(2026, 3, 2), "1956.54"),
    ],
)
def test_unknown_probation_does_not_reduce_a_covered_month(
    ccnl: str, level: str, hire: date, expected: str
) -> None:
    """May 29 ends the schedule; old May quotas were 20/22 and 21/22.

    Autoscuole pays 1057.07 + 442.41 + 10.33 = 1509.81 (old 1372.55).
    Logistica pays 1916.84 + 30.00 + 9.70 = 1956.54 (old 1867.61).
    """
    period = EmploymentPeriod(hire, date(2026, 5, 29))
    result = _run(5, _employment(period, ccnl=ccnl, level=level))
    assert _base_salary(result) == ("pay_chain_applied", Decimal(expected))
    assert not any(i.code == "probation_exit_unknown" for i in result.issues)


def test_covered_logistica_hire_does_not_need_the_legacy_section() -> None:
    """Feb 2: 1916.84 + 30.00 + 9.70 = 1956.54, no daily division."""
    worker = _employment(
        EmploymentPeriod(date(2026, 2, 2)),
        ccnl="logistica-trasporto-confetra",
        level="3",
    )
    result = _run(2, worker)
    assert _base_salary(result) == ("pay_chain_applied", Decimal("1956.54"))
    assert not any(i.fact == "legacy_section_applicable" for i in result.issues)


@pytest.mark.parametrize("hire_day", [1, 2])
def test_chimica_hourly_cap_uses_the_whole_paid_month(hire_day: int) -> None:
    """96 h x 2360.26/175 is 1294.77 before the cap.

    January has 22 payroll weekdays; 96 h leaves 10 eight-hour days.
    The cap is max(2360.26 - 80 x 13.4872, 88 x 13.4872) = 1281.28.
    """
    worker = _employment(
        EmploymentPeriod(date(2026, 1, hire_day)),
        ccnl="chimica-farmaceutica-federchimica",
        level="D1",
    )
    off = AbsenceEvent(date(2026, 1, 2), Decimal(96))
    result = _run(1, worker, PeriodFacts(events=(off,)))
    (item,) = [i for i in result.pay_items if i.kind == "absence_deduction"]
    assert item.amount == Decimal("1281.28")


@pytest.mark.parametrize(
    ("month", "hire_day", "week_days", "expected", "warn"),
    [
        (5, 4, None, "2158.26", True),
        (5, 4, 5, "2158.26", False),
        (5, 4, 6, "1992.24", False),
        (2, 2, None, "2158.26", False),
        (5, 5, None, "1909.23", False),
    ],
)
def test_default_week_only_warns_if_the_six_day_result_differs(
    month: int, hire_day: int, week_days: int | None, expected: str, warn: bool
) -> None:
    """May 4: 2158.26 or x 24/26; May 5: x 23/26 on both weeks.

    Feb 2 misses only Sunday on either week. May 4 misses Saturday on six
    days only, as May 1 is a public holiday.
    """
    worker = _employment(EmploymentPeriod(date(2026, month, hire_day)))
    result = _run(month, replace(worker, full_time_week_days=week_days))
    assert _base_salary(result)[1] == Decimal(expected)
    notices = [i for i in result.issues if i.fact == "full_time_week_days"]
    if warn:
        (notice,) = notices
        assert (notice.code, notice.status.value, notice.blocks) == (
            "missing_fact",
            "provisional",
            False,
        )
        assert "Employment.full_time_week_days" in notice.message
    else:
        assert not notices


@pytest.mark.parametrize("whole", [False, True])
def test_covered_hire_pays_all_fixed_elements_before_absence(whole: bool) -> None:
    """1057.07 + 442.41 + 10.33 + 100 = 1609.81.

    One day deducts 1609.81/22 = 73.17, leaving 1536.64. Absence from the
    hire through the last working day deducts all 1609.81, leaving zero.
    """
    worker = replace(
        _employment(
            EmploymentPeriod(date(2026, 2, 2)), ccnl="autoscuole-unasca", level="4"
        ),
        individual_elements=(IndividualElement("superminimo", Decimal(100)),),
    )
    absence = AbsenceEvent(
        date(2026, 2, 2),
        Decimal(160 if whole else 8),
        end_date=date(2026, 2, 27) if whole else None,
        no_pay_due=whole,
    )
    result = _run(2, worker, PeriodFacts(events=(absence,)))
    assert _base_salary(result) == ("pay_chain_applied", Decimal("1609.81"))
    allowances = sorted(
        i.amount for i in result.pay_items if i.kind == "fixed_allowance_earning"
    )
    assert allowances == list(map(Decimal, ("10.33", "100", "442.41")))
    (deduction,) = [i for i in result.pay_items if i.kind == "absence_deduction"]
    assert deduction.amount == Decimal("1609.81" if whole else "73.17")
    assert result.period_gross - deduction.amount == Decimal(0 if whole else "1536.64")
