"""Assaeroporti art. G38: twenty days for each year of service.

"giorni 20 per ogni anno di anzianità, con un minimo di 2 mesi ed un
massimo di 8 mesi per i livelli 1S, 1, 2A e 2B [...] L'anno di anzianità
non compiuto verrà conteggiato per dodicesimi, computandosi come mese
intero la frazione di mese pari a superiore ai 15 giorni."
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.termination.notice.service.rules import (
    conventional_months,
    counted_service,
    per_year,
    service_band,
)
from italian_payroll_engine.termination.notice.service.steps.rules import (
    AnnualNoticeSteps,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 1, 1)
_SOURCE = SenioritySource.EMPLOYER_RECORDS
_SERVICE = SeniorityFact(12, _ACT, _SOURCE)
_DISMISSAL = TerminationCause.DISMISSAL
_RESIGNATION = TerminationCause.RESIGNATION

_BAND = NoticeBand(
    levels=("1",),
    causes=(_DISMISSAL,),
    months=1,
    days_per_year=20,
    minimum_days=60,
    maximum_days=240,
)


def _rules(ccnl: str = "trasporto-aereo-assaeroporti") -> NoticeRules:
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice


@pytest.mark.parametrize(
    ("months", "round_up", "notice"),
    [
        (12, True, (2, 0)),  # 20 days, the minimum of 2 months
        (40, True, (0, 67)),  # 66.67 days, rounded up
        (40, False, (0, 66)),  # rounded down
        (54, True, (3, 0)),  # 90 days, whole months
        (156, True, (8, 0)),  # 260 days, the maximum of 8 months
    ],
)
def test_the_days_of_the_twelfths_of_service(
    months: int, round_up: bool, notice: tuple[int, int]
) -> None:
    """Twenty days a year in twelfths, held within 60 and 240 days."""
    band = per_year(_BAND, months, round_up=round_up)

    assert (band.months, band.days, band.days_per_year) == (*notice, None)


def test_a_band_of_fixed_length_is_left_as_it_is() -> None:
    """Without days per year the band is the CCNL's."""
    band = NoticeBand(levels=("1",), causes=(TerminationCause.DISMISSAL,), months=2)

    assert per_year(band, 100, round_up=True) is band


def test_a_band_without_limits_is_the_days_of_the_service() -> None:
    """No minimum nor maximum: the days of the service alone."""
    band = NoticeBand(
        levels=("1",), causes=(TerminationCause.DISMISSAL,), days_per_year=20
    )

    assert per_year(band, 6, round_up=True).days == 10


@pytest.mark.parametrize(
    ("recorded_months", "as_of"), [(0, date(2023, 1, 20)), (36, date(2026, 1, 20))]
)
@pytest.mark.parametrize(
    ("day", "counted"),
    [
        (date(2026, 3, 20), (38, False)),  # a month completes
        (date(2026, 4, 3), (38, False)),  # 14 days past it: dropped
        (date(2026, 4, 4), (39, False)),  # 15 days: a whole month
    ],
)
def test_a_part_month_of_fifteen_days_is_a_whole_month(
    day: date, counted: tuple[int, bool], recorded_months: int, as_of: date
) -> None:
    """From hire or a later record, the 38th month ends on 20 March 2026."""
    fact = SeniorityFact(recorded_months, as_of, _SOURCE)

    assert counted_service(_rules(), fact, day) == counted


def test_a_ccnl_counting_the_service_to_the_day() -> None:
    """Without the rule a part month is a part month."""
    rules = _rules("aziende-termali-federterme")
    fact = SeniorityFact(
        months=0, as_of=date(2023, 1, 20), source=SenioritySource.EMPLOYER_RECORDS
    )

    assert counted_service(rules, fact, date(2026, 4, 10)) == (38, True)


def test_a_band_needs_a_length() -> None:
    """Days per year are a length of notice."""
    with pytest.raises(ValidationError, match="months, days or days per year"):
        NoticeBand(levels=("1",), causes=(TerminationCause.DISMISSAL,))


def _of_level(**changes: object) -> NoticeBand:
    facts: dict[str, object] = {
        "levels": ("D",),
        "causes": (TerminationCause.DISMISSAL,),
        "months": 1,
    }
    return NoticeBand.model_validate(facts | changes)


def _with_bands(*bands: NoticeBand, **changes: object) -> NoticeRules:
    return NoticeRules.model_validate({
        "bands": bands,
        "provenance": _rules("poste-italiane-k700").provenance,
        **changes,
    })


def _terms(rules: NoticeRules) -> NoticeTerms:
    return NoticeTerms(
        rules=rules,
        level="D",
        seniority=_SERVICE,
        ended_on=date(2026, 1, 31),
        ended_by=_DISMISSAL,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(14),
        rule="notice",
        rule_version="1",
    )


@pytest.mark.parametrize(
    ("changes", "weekly_hours", "ground"),
    [
        ({"grounds": (DismissalGround.CLOSURE,)}, None, DismissalGround.CLOSURE),
        ({"weekly_hours_from": 25}, Decimal(30), None),
        ({"hired_from": date(2025, 1, 1)}, None, None),
        ({"acts_from": _ACT}, None, None),
    ],
    ids=["ground", "weekly_hours", "hire_cohort", "receipt_date"],
)
def test_the_band_matching_the_stated_fact_is_chosen(
    changes: dict[str, object],
    weekly_hours: Decimal | None,
    ground: DismissalGround | None,
) -> None:
    """Two months for the matching band, before the fallback of one month."""
    rules = _with_bands(_of_level(months=2, **changes), _of_level())
    terms = replace(_terms(rules), hired_on=date(2025, 1, 1), weekly_hours=weekly_hours)

    band, _ = service_band(terms, _DISMISSAL, _ACT, ground)

    assert band is not None
    assert band.months == 2


@pytest.mark.parametrize(("day", "notice_months"), [(_ACT, 1), (date(2026, 1, 2), 2)])
def test_a_share_of_the_former_service_is_credited(
    day: date, notice_months: int
) -> None:
    """60 months less half of 24 is 48; one extra day crosses the ceiling."""
    rules = _with_bands(
        _of_level(up_to_months=48),
        _of_level(months=2),
        prior_operaio_shares={"impiegato": Decimal("0.5")},
    )
    seniority = SeniorityFact(60, _ACT, _SOURCE, operaio_months=24)
    terms = replace(
        _terms(rules), seniority=seniority, category=WorkerCategory.IMPIEGATO
    )

    band, months = service_band(terms, _DISMISSAL, day)

    assert band is not None
    assert (months, band.months) == (48, notice_months)


@pytest.mark.parametrize(
    ("share", "former_months"),
    [(None, 4), (Decimal("0.5"), None)],
    ids=["no_rule", "no_former_service_stated"],
)
def test_the_legacy_share_needs_both_a_rule_and_former_service(
    share: Decimal | None, former_months: int | None
) -> None:
    """Neither missing input reduces the 12 recognised months."""
    rules = _with_bands(_of_level(), prior_operaio_share=share)
    terms = replace(
        _terms(rules),
        seniority=replace(_SERVICE, operaio_months=former_months),
        category=WorkerCategory.IMPIEGATO,
    )

    _, months = service_band(terms, _DISMISSAL, _ACT)

    assert months == 12


def test_the_service_from_hire_rule_counts_only_the_current_employment() -> None:
    """With 12 recognised months, only the six since the July hire count."""
    rules = _with_bands(_of_level(), service_from_hire=True)
    terms = replace(_terms(rules), hired_on=date(2025, 7, 1))

    _, months = service_band(terms, _DISMISSAL, _ACT)

    assert months == 6


def test_conventional_months_are_added_before_selecting_the_band() -> None:
    """Only three of the five stated months count: 12 + 3 exceeds 14."""
    rules = _with_bands(
        _of_level(up_to_months=14),
        _of_level(months=2),
        conventional_seniority_max_months=3,
    )

    band, months = service_band(_terms(rules), _DISMISSAL, _ACT, conventional=5)

    assert band is not None
    assert (months, band.months) == (15, 2)


@pytest.mark.parametrize(("cause", "days"), [(_DISMISSAL, 2), (_RESIGNATION, 1)])
def test_per_year_notice_rounds_fractional_days_in_the_workers_favour(
    cause: TerminationCause, days: int
) -> None:
    """One month at 20 days per year yields 20/12 days before rounding."""
    rules = _with_bands(_of_level(causes=(cause,), months=0, days_per_year=20))
    terms = replace(
        _terms(rules), seniority=SeniorityFact(1, _ACT, _SOURCE), ended_by=cause
    )

    band, _ = service_band(terms, cause, _ACT)

    assert band is not None
    assert (band.months, band.days) == (0, days)


@pytest.mark.parametrize(("cause", "days"), [(_DISMISSAL, 23), (_RESIGNATION, 22)])
def test_the_fraction_of_a_stepped_notice_rounds_in_the_workers_favour(
    cause: TerminationCause, days: int
) -> None:
    """The six excess months earn 15 days; half of (30 + 15) is 22.5 days."""
    steps = AnnualNoticeSteps(
        after_months=6, days_per_year=15, rounding_months=6, cap_months=2
    )
    rules = _with_bands(
        _of_level(causes=(cause,), annual_steps=steps, notice_divisor=2)
    )
    terms = replace(_terms(rules), ended_by=cause)

    band, _ = service_band(terms, cause, _ACT)

    assert band is not None
    assert (band.months, band.days) == (0, days)


def test_conventional_seniority_under_a_ccnl_without_it_names_the_input() -> None:
    """The refusal points at the stated months of the notice."""
    rules = _rules("poste-italiane-k700")

    with pytest.raises(InvalidInputError) as refused:
        conventional_months(rules, 12)

    assert (refused.value.field, refused.value.feature) == (
        "NoticeIndemnityEvent.conventional_seniority_months",
        "termination_notice",
    )


def test_whole_months_of_a_per_year_notice_replace_the_base_days() -> None:
    """20 days a year for 36 months are 60 days: two months and no days."""
    band = per_year(_BAND.model_copy(update={"days": 7}), 36, round_up=True)

    assert (band.months, band.days) == (2, 0)
