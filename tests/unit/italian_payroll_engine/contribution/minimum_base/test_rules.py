"""The minimum INPS base of a run: the daily minimale and its exclusions.

Rule of INPS circ. 6/2026: par. 1, a daily minimum of 58.13 EUR (9.5% of
the 611.85 EUR minimum FPLD pension, D.L. 463/1983 art. 7 c. 1); par. 4,
the part-time hourly minimum of D.Lgs. 81/2015 art. 11 c. 1, "58,13 euro x
6/40 = 8,72 euro" for a 40-hour week and "58,13 euro x 5/36 = 8,07 euro"
for 36 hours on five days.  A fully paid month counts 26 days (6 x 52 /
12).  Art. 7 c. 5 excludes apprentices and operai agricoli.  Every
expected value below is worked by hand in its docstring.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.minimum_base.day.models import AbsentTime
from italian_payroll_engine.contribution.minimum_base.models import (
    HourlyMinimum,
    MinimumBaseRule,
    MonthPosition,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import (
    _needs_monthly_count,
    resolve_minimum_base,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_D = Decimal
_LOCATION = SourceLocation(
    source_document=SourceDocument(
        document_id="inps-circolare-6-2026",
        title="INPS Circolare n. 6 del 30 gennaio 2026",
        kind=SourceKind.INPS_CIRCOLARE,
    ),
    section="par. 1; par. 4",
)
_PRIVATE = MinimumBaseRule(
    daily=_D("58.13"),
    week_days=6,
    monthly_days=26,
    hourly=(HourlyMinimum(full_time_weekly_hours=_D(40), amount=_D("8.72")),),
    provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=_LOCATION),
)
#: Circ. 6/2026 Tabella A, operaio agricolo 51.70; circ. 43/2026 par. 5, 8.94.
_AGRICULTURE = _PRIVATE.model_copy(
    update={
        "daily_by_category": {WorkerCategory.OPERAIO: _D("51.70")},
        "hourly": (
            *_PRIVATE.hourly,
            HourlyMinimum(full_time_weekly_hours=_D(39), amount=_D("8.94")),
        ),
        "hourly_categories": frozenset({WorkerCategory.OPERAIO}),
    }
)
#: Industria: only the dirigenti have a higher minimum.
_INDUSTRY = _PRIVATE.model_copy(
    update={"daily_by_category": {WorkerCategory.DIRIGENTE: _D("160.77")}}
)
_PUBLIC = MinimumBaseRule(
    daily=_D("58.13"),
    week_days=5,
    monthly_days=None,
    hourly=(HourlyMinimum(full_time_weekly_hours=_D(36), amount=_D("8.07")),),
)
_SHORT_SPAN = (date(2026, 3, 30), date(2026, 3, 31))


@pytest.mark.parametrize(
    ("position", "needs_count"),
    [
        (MonthPosition(_D(50)), True),
        (MonthPosition(_D(50), span=_SHORT_SPAN, counted_hours=_D(14)), True),
        (
            MonthPosition(_D(50), span=_SHORT_SPAN, weekly_hours=_D(18)),
            True,
        ),
        (
            MonthPosition(
                _D(50),
                span=_SHORT_SPAN,
                weekly_hours=_D(18),
                full_time_weekly_hours=_D(36),
            ),
            True,
        ),
        (MonthPosition(_D(50), span=(date(2026, 3, 27), _SHORT_SPAN[1])), True),
        (MonthPosition(_D(50), span=_SHORT_SPAN), False),
        (
            MonthPosition(
                _D(50),
                span=_SHORT_SPAN,
                weekly_hours=_D(36),
                full_time_weekly_hours=_D(36),
            ),
            False,
        ),
    ],
)
def test_unknown_monthly_count(position: MonthPosition, needs_count: bool) -> None:
    """Only a weekday-only, monthly paid full-time span resolves on its dates."""
    assert _needs_monthly_count(_PUBLIC, position) is needs_count
    assert not _needs_monthly_count(_PRIVATE, position)


def test_public_weekend_span_uses_the_stated_schedule() -> None:
    """One of three dates is scheduled: EUR 50 is raised only with the calendar."""
    public = _PUBLIC.model_copy(update={"daily": _D("58.20")})
    span = (date(2026, 3, 27), date(2026, 3, 29))
    unknown = resolve_minimum_base(public, _D(50), MonthPosition(_D(50), span=span))
    known = resolve_minimum_base(
        public, _D(50), MonthPosition(_D(50), span=span, scheduled_days=1)
    )
    assert (unknown.base, unknown.reason) == (
        _D(50),
        MinimumBaseReason.MONTHLY_DAYS_UNSOURCED,
    )
    assert (known.base, known.days, known.undetermined) == (_D("58.20"), 1, False)


def test_public_partial_month_with_one_unpaid_day() -> None:
    """Monday unpaid and Tuesday paid: one daily minimum instead of EUR 50."""
    public = _PUBLIC.model_copy(update={"daily": _D("58.20")})
    position = MonthPosition(_D(50), span=_SHORT_SPAN, absent=AbsentTime(1, 1, None))
    minimum = resolve_minimum_base(public, _D(50), position)
    assert (minimum.base, minimum.days, minimum.undetermined) == (_D("58.20"), 1, False)


#: 26 x 58.13.
_FULL_MONTH = _D("1511.38")


#: A full month of a full-time worker paid 1,437.20.
_FULL_TIME = MonthPosition(month_pay=_D("1437.20"))


def _part_time(full_time: int) -> MonthPosition:
    return MonthPosition(
        month_pay=_D("718.60"),
        weekly_hours=_D(20),
        full_time_weekly_hours=_D(full_time),
    )


def test_full_month_below_the_minimum_is_raised() -> None:
    """1,437.20 < 26 x 58.13 = 1,511.38: contributed on 1,511.38."""
    minimum = resolve_minimum_base(_PRIVATE, _D("1437.20"), _FULL_TIME)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (minimum.minimum, minimum.base, minimum.bound) == (_FULL_MONTH,) * 3
    assert not minimum.undetermined
    assert minimum.source == _LOCATION


def test_full_month_above_the_minimum_is_kept() -> None:
    """1,600.00 >= 1,511.38: the base is the pay, no minimum is needed."""
    minimum = resolve_minimum_base(_PRIVATE, _D("1600.00"), _FULL_TIME)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM
    assert (minimum.minimum, minimum.base) == (None, _D("1600.00"))


def test_part_time_is_raised_to_the_hourly_minimum() -> None:
    """20 of 40 hours: 8.72 x 20 hours x 26 / 6 days = 755.733, so 755.73."""
    minimum = resolve_minimum_base(_PRIVATE, _D("718.60"), _part_time(40))

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert minimum.base == _D("755.73")


def test_part_time_between_bound_and_published_minimum_is_raised() -> None:
    """755.70 is below 755.73: the published 8.72 sets the bound too."""
    minimum = resolve_minimum_base(_PRIVATE, _D("755.70"), _part_time(40))

    assert minimum.base == _D("755.73")


def test_part_time_of_an_unpublished_week_is_undetermined() -> None:
    """20 of 38 hours: up to 58.13 x 6/38 x 20 x 26/6 = 795.4568, so 795.46.

    INPS publishes no hourly minimum of a 38-hour week and the days of its
    normal week are not known: 700.00 cannot be compared.
    """
    minimum = resolve_minimum_base(_PRIVATE, _D("700.00"), _part_time(38))

    assert minimum.reason is MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED
    assert minimum.bound == _D("795.46")
    assert minimum.undetermined
    assert (minimum.minimum, minimum.base) == (None, _D("700.00"))


def test_art_7_c_5_apprentice_keeps_the_pay() -> None:
    """Apprentices are contributed on the pay, 900.00."""
    position = replace(_FULL_TIME, apprentice=True)
    minimum = resolve_minimum_base(_AGRICULTURE, _D("900.00"), position)

    assert minimum.reason is MinimumBaseReason.APPRENTICE
    assert minimum.base == _D("900.00")
    assert not minimum.undetermined


def test_operaio_agricolo_is_raised_to_51_70() -> None:
    """Art. 7 c. 5 keeps the 51.70: 900.00 is raised to 26 x 51.70."""
    position = replace(_FULL_TIME, category=WorkerCategory.OPERAIO)
    minimum = resolve_minimum_base(_AGRICULTURE, _D("900.00"), position)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (minimum.bound, minimum.base) == (_D("1344.20"), _D("1344.20"))


def test_part_time_operaio_agricolo_takes_8_94() -> None:
    """20 of 39 hours: 8.94 x 20 x 26 / 6 = 774.80, not 51.70 x 6/39."""
    position = MonthPosition(
        month_pay=_D("700.00"),
        category=WorkerCategory.OPERAIO,
        weekly_hours=_D(20),
        full_time_weekly_hours=_D(39),
    )
    minimum = resolve_minimum_base(_AGRICULTURE, _D("600.00"), position)

    assert minimum.base == _D("774.80")


def test_unknown_category_of_industria_takes_58_13() -> None:
    """A higher dirigente minimum alone does not need the category."""
    minimum = resolve_minimum_base(_INDUSTRY, _D("1000.00"), _FULL_TIME)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert minimum.base == _FULL_MONTH


def test_an_indemnified_month_keeps_the_pay() -> None:
    """A month of maternity leave: only the 246.52 top-up is contributed.

    The days are credited with figurative contributions (D.Lgs. 151/2001
    art. 25): the employer pays no day the daily minimum is counted on,
    even with an absence in the month.
    """
    position = replace(_FULL_TIME, benefit=True, indemnified=True)
    minimum = resolve_minimum_base(_PRIVATE, _D("246.52"), position)

    assert minimum.reason is MinimumBaseReason.INDEMNIFIED_MONTH
    assert minimum.base == _D("246.52")
    assert not minimum.undetermined


def test_impiegato_agricolo_keeps_the_minimum() -> None:
    """The impiegati take 58.13 here: 1,000.00 is raised to 1,511.38."""
    position = replace(_FULL_TIME, category=WorkerCategory.IMPIEGATO)
    minimum = resolve_minimum_base(_AGRICULTURE, _D("1000.00"), position)

    assert minimum.base == _FULL_MONTH


@pytest.mark.parametrize(
    ("position", "reason"),
    [
        (_FULL_TIME, MinimumBaseReason.CATEGORY_UNKNOWN),
        (
            replace(
                _FULL_TIME,
                category=WorkerCategory.IMPIEGATO,
                unread=MinimumBaseReason.DAYS_PAID_BY_NOBODY,
            ),
            MinimumBaseReason.DAYS_PAID_BY_NOBODY,
        ),
        (
            replace(
                _FULL_TIME,
                category=WorkerCategory.IMPIEGATO,
                absent=AbsentTime(3, 4, _D(24), MinimumBaseReason.WEEK_PARTLY_ABSENT),
            ),
            MinimumBaseReason.WEEK_PARTLY_ABSENT,
        ),
        (
            replace(_FULL_TIME, category=WorkerCategory.IMPIEGATO, hourly=True),
            MinimumBaseReason.PAID_BY_THE_HOUR,
        ),
    ],
)
def test_open_month_below_the_bound_is_undetermined(
    position: MonthPosition, reason: MinimumBaseReason
) -> None:
    """No category or no count of the days: 1,000.00 < 1,511.38 stays open."""
    minimum = resolve_minimum_base(_AGRICULTURE, _D("1000.00"), position)

    assert minimum.reason is reason
    assert minimum.undetermined
    assert minimum.base == _D("1000.00")


def test_pay_added_to_a_month_below_the_minimum_is_undetermined() -> None:
    """An adjustment for a worker paid 1,437.20 a month stays open.

    Whether it counts toward the 1,511.38 of its month is not sourced.
    """
    position = replace(_FULL_TIME, adds_to_month=True)
    minimum = resolve_minimum_base(_PRIVATE, _D("300.00"), position)

    assert minimum.reason is MinimumBaseReason.PAY_ADDED_TO_MONTH
    assert minimum.base == _D("300.00")


@pytest.mark.parametrize("category", [None, WorkerCategory.OPERAIO])
def test_an_extra_month_has_no_minimum(category: WorkerCategory | None) -> None:
    """A 14th of 718.60, of a worker paid 1,437.20 a month, keeps its pay.

    The bound of the month, 26 x 58.13 = 1,511.38, stays on the result; the
    base is the same whatever the category, known or not.
    """
    position = replace(
        _FULL_TIME, adds_to_month=True, extra_month=True, category=category
    )
    minimum = resolve_minimum_base(_PRIVATE, _D("718.60"), position)

    assert minimum.reason is MinimumBaseReason.EXTRA_MONTH
    assert not minimum.undetermined
    assert minimum.minimum is None
    assert minimum.bound == _D("1511.38")
    assert minimum.base == _D("718.60")


def test_an_extra_month_of_a_worker_above_the_minimum_needs_no_reading() -> None:
    """A monthly pay of 1,600.00 is above 1,511.38: no question is open."""
    position = MonthPosition(
        month_pay=_D("1600.00"), adds_to_month=True, extra_month=True
    )
    minimum = resolve_minimum_base(_PRIVATE, _D("800.00"), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM


def test_pay_added_to_a_month_above_the_minimum_is_kept() -> None:
    """A monthly pay of 1,600.00 reaches 1,511.38 alone: 300.00 is kept."""
    position = MonthPosition(month_pay=_D("1600.00"), adds_to_month=True)
    minimum = resolve_minimum_base(_PRIVATE, _D("300.00"), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM
    assert minimum.base == _D("300.00")


@pytest.mark.parametrize(
    ("actual", "reason"),
    [
        ("470.00", MinimumBaseReason.ABOVE_MINIMUM),
        ("465.03", MinimumBaseReason.RAISED_TO_MINIMUM),
    ],
)
def test_partial_month_is_counted_on_its_working_days(
    actual: str, reason: MinimumBaseReason
) -> None:
    """Employed from Monday 22 to Tuesday 30 June 2026: 465.04.

    8 days of a six-day week (22-27, 29, 30): 8 x 58.13 = 465.04.
    """
    position = replace(_FULL_TIME, span=(date(2026, 6, 22), date(2026, 6, 30)))
    minimum = resolve_minimum_base(_PRIVATE, _D(actual), position)

    assert minimum.bound == _D("465.04")
    assert minimum.reason is reason
    assert minimum.base == max(_D(actual), _D("465.04"))
    raised = reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert minimum.days == (8 if raised else None)


@pytest.mark.parametrize(
    ("actual", "reason"),
    [
        ("1600.00", MinimumBaseReason.ABOVE_MINIMUM),
        ("1520.00", MinimumBaseReason.MONTHLY_DAYS_UNSOURCED),
    ],
)
def test_sector_without_a_day_count_is_bounded_by_a_six_day_week(
    actual: str, reason: MinimumBaseReason
) -> None:
    """Even on a five-day week the count may be of six-day weeks.

    A calendar month holds at most 27 days of a six-day week (31 days from
    a Monday): 27 x 58.13 = 1,569.51.
    """
    minimum = resolve_minimum_base(_PUBLIC, _D(actual), _FULL_TIME)

    assert minimum.bound == _D("1569.51")
    assert minimum.reason is reason
    assert minimum.source is None


#: Industria of Tabella A: the dirigenti have a daily minimum of 160.77.
_INDUSTRY = _PRIVATE.model_copy(
    update={"daily_by_category": {WorkerCategory.DIRIGENTE: _D("160.77")}}
)


def test_dirigente_is_raised_to_the_minimum_of_the_qualifica() -> None:
    """2,500.00 < 26 x 160.77 = 4,180.02: contributed on 4,180.02."""
    position = replace(_FULL_TIME, category=WorkerCategory.DIRIGENTE)
    minimum = resolve_minimum_base(_INDUSTRY, _D("2500.00"), position)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (minimum.minimum, minimum.base, minimum.bound) == (_D("4180.02"),) * 3


def test_other_qualifiche_keep_the_general_minimum() -> None:
    """An impiegato of industria at 1,600.00 is above 1,511.38."""
    position = replace(_FULL_TIME, category=WorkerCategory.IMPIEGATO)
    minimum = resolve_minimum_base(_INDUSTRY, _D("1600.00"), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM
    assert minimum.bound == _FULL_MONTH


def test_part_time_dirigente_has_no_published_hourly_minimum() -> None:
    """20 of 40 hours: up to 160.77 x 6/40 x 20 x 26/6 = 2,090.01.

    The published 8.72 is the hourly minimum of 58.13: INPS publishes none
    of the dirigenti, so 1,500.00 cannot be compared.
    """
    position = replace(_part_time(40), category=WorkerCategory.DIRIGENTE)
    minimum = resolve_minimum_base(_INDUSTRY, _D("1500.00"), position)

    assert minimum.reason is MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED
    assert minimum.bound == _D("2090.01")


#: An operaio agricolo paid by the hour, 1,000.00 in the month.
_OTD = MonthPosition(
    month_pay=_D("1000.00"), hourly=True, category=WorkerCategory.OPERAIO
)
_DAILY_PAID = _AGRICULTURE.model_copy(
    update={"daily_paid_categories": frozenset({WorkerCategory.OPERAIO})}
)


@pytest.mark.parametrize(
    ("days", "reason", "base"),
    [
        (25, MinimumBaseReason.RAISED_TO_MINIMUM, "1292.50"),
        (15, MinimumBaseReason.ABOVE_MINIMUM, "1000.00"),
    ],
)
def test_daily_paid_operaio_counts_the_days_of_presence(
    days: int, reason: MinimumBaseReason, base: str
) -> None:
    """PosAgri <NumeroGiornate>: 51.70 x 25 = 1,292.50; 15 days, 775.50."""
    position = replace(
        _OTD, presence_days=days, span=(date(2026, 3, 9), date(2026, 3, 31))
    )
    minimum = resolve_minimum_base(_DAILY_PAID, _D("1000.00"), position)

    assert minimum.reason is reason
    assert minimum.base == _D(base)
    assert not minimum.undetermined


@pytest.mark.parametrize(
    ("actual", "reason"),
    [
        ("1000.00", MinimumBaseReason.PRESENCE_DAYS_UNKNOWN),
        ("1400.00", MinimumBaseReason.ABOVE_MINIMUM),
    ],
)
def test_daily_paid_operaio_without_days(
    actual: str, reason: MinimumBaseReason
) -> None:
    """Below 26 x 51.70 = 1,344.20 the days decide; above it nothing can raise it."""
    minimum = resolve_minimum_base(_DAILY_PAID, _D(actual), _OTD)

    assert minimum.reason is reason
    assert minimum.bound == _D("1344.20")


@pytest.mark.parametrize(
    "position",
    [
        replace(_OTD, presence_days=25, suspended=True),
        replace(_OTD, presence_days=25, absent=AbsentTime(1, 1, _D(8))),
        replace(_OTD, presence_days=25, adds_to_month=True),
        replace(_OTD, presence_days=25, category=WorkerCategory.IMPIEGATO),
        replace(
            _OTD, presence_days=25, weekly_hours=_D(20), full_time_weekly_hours=_D(39)
        ),
    ],
    ids=["sick", "absent", "added-pay", "other-category", "part-time"],
)
def test_other_hourly_positions_keep_the_month_rule(position: MonthPosition) -> None:
    """Outside the daily-paid case the days are not read: still undetermined."""
    minimum = resolve_minimum_base(_DAILY_PAID, _D("500.00"), position)

    assert minimum.undetermined
    assert minimum.reason is not MinimumBaseReason.PRESENCE_DAYS_UNKNOWN
