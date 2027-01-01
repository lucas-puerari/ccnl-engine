"""Assaeroporti art. G38: twenty days for each year of service.

"giorni 20 per ogni anno di anzianità, con un minimo di 2 mesi ed un
massimo di 8 mesi per i livelli 1S, 1, 2A e 2B [...] L'anno di anzianità
non compiuto verrà conteggiato per dodicesimi, computandosi come mese
intero la frazione di mese pari a superiore ai 15 giorni."
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.termination.notice.service.rules import (
    conventional_months,
    counted_service,
    per_year,
    service_band,
)
from tests.mutation.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_BAND = NoticeBand(
    levels=("1",),
    causes=(TerminationCause.DISMISSAL,),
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
    ("day", "counted"),
    [
        (date(2026, 3, 20), (38, False)),  # a month completes
        (date(2026, 4, 3), (38, False)),  # 14 days past it: dropped
        (date(2026, 4, 4), (39, False)),  # 15 days: a whole month
    ],
)
def test_a_part_month_of_fifteen_days_is_a_whole_month(
    day: date, counted: tuple[int, bool]
) -> None:
    """From 20 January 2023: 15 days past a month count it, 14 are dropped."""
    fact = SeniorityFact(
        months=0, as_of=date(2023, 1, 20), source=SenioritySource.EMPLOYER_RECORDS
    )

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


@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [
        ("5", WorkerCategory.IMPIEGATO, "2045.84"),  # one month
        ("1S", WorkerCategory.QUADRO, "5932.45"),  # two months
    ],
)
def test_the_minimum_of_fourteen_months_of_service(
    level: str, category: WorkerCategory, amount: str
) -> None:
    """Fourteen months are 24 days, rounded up: the minimum, from 16 March.

    The EDR is not in the pay of the indemnity (art. G22).
    """
    decisions, _ = _march(
        "trasporto-aereo-assaeroporti",
        level,
        category,
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
    )

    assert decisions[0] == ("notice_indemnity_due", Decimal(amount))


def _of_level(**changes: object) -> NoticeBand:
    facts: dict[str, object] = {
        "levels": ("D",),
        "causes": (TerminationCause.DISMISSAL,),
        "months": 1,
    }
    return NoticeBand.model_validate(facts | changes)


@pytest.mark.parametrize(
    ("changes", "facts"),
    [
        (
            {"grounds": (DismissalGround.CLOSURE,)},
            {"ground": DismissalGround.CLOSURE},
        ),
        ({"weekly_hours_from": 25}, {"weekly_hours": Decimal(30)}),
    ],
    ids=["ground", "weekly_hours"],
)
def test_the_band_of_the_ground_and_of_the_hours_is_chosen(
    changes: dict[str, object], facts: dict[str, object]
) -> None:
    """Two months for the stated fact, before the band of one month."""
    rules = _rules("poste-italiane-k700").model_copy(
        update={"bands": (_of_level(months=2, **changes), _of_level())}
    )
    terms = _terms(rules=rules, weekly_hours=facts.get("weekly_hours"))
    ground = facts.get("ground")
    assert ground is None or isinstance(ground, DismissalGround)

    band, _ = service_band(terms, TerminationCause.DISMISSAL, date(2026, 1, 1), ground)

    assert band is not None
    assert band.months == 2


def test_a_share_of_the_former_service_is_credited() -> None:
    """60 months, 24 of them as operaio at half: 36 + 12 = 48."""
    rules = _rules("poste-italiane-k700").model_copy(
        update={
            "bands": (_of_level(),),
            "prior_operaio_shares": {"impiegato": Decimal("0.5")},
        }
    )
    seniority = SeniorityFact(
        months=60,
        as_of=date(2026, 1, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        operaio_months=24,
    )
    terms = _terms(rules=rules, seniority=seniority, category=WorkerCategory.IMPIEGATO)

    _, months = service_band(terms, TerminationCause.DISMISSAL, date(2026, 1, 1))

    assert months == 48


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
