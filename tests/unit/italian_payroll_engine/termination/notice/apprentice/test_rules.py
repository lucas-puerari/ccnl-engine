"""The notice of a withdrawal at the end of an apprenticeship, on stub terms."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    DismissalGround,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.termination.notice.apprentice.rules import (
    apprentice_end_period,
    apprentice_notice,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.models import NoticeRules
from tests.unit.italian_payroll_engine.termination.notice.apprentice.builders import (
    terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_END = date(2026, 3, 31)
_D = TerminationCause.DISMISSAL


def _terms(
    *, days: int | None = 30, end: date | None = _END, rules: bool = True
) -> NoticeTerms:
    return cast(
        "NoticeTerms",
        SimpleNamespace(
            rules=SimpleNamespace(
                apprentice_end_days=days,
                apprentice_end_months=None,
                apprentice_end_by_level=False,
            )
            if rules
            else None,
            training_ended_on=end,
            level="4",
            week_days=None,
            holidays=None,
            absences=(),
        ),
    )


def test_the_days_run_from_the_day_after_the_end_of_training() -> None:
    """30 days from 1 April, of the band of the level and the cause."""
    period = apprentice_end_period(
        NoticeIndemnityEvent(date(2026, 3, 10)), _terms(), _D, _END
    )

    assert period is not None
    assert (period.first_day, period.last_day) == (date(2026, 4, 1), date(2026, 4, 30))
    assert period.band.levels == ("4",)
    assert period.band.causes == (_D,)
    assert period.band.days == 30


@pytest.mark.parametrize(
    ("received", "ended"),
    [(_END, _END), (date(2026, 3, 10), None), (date(2026, 3, 10), date(2026, 5, 15))],
    ids=["act-on-the-last-day", "end-not-stated", "ends-after-the-term"],
)
def test_an_act_by_the_term_and_an_end_from_it_withdraw_at_the_term(
    received: date, ended: date | None
) -> None:
    """The act on the last day of training still counts."""
    period = apprentice_end_period(NoticeIndemnityEvent(received), _terms(), _D, ended)

    assert period is not None
    assert period.first_day == date(2026, 4, 1)


@pytest.mark.parametrize(
    ("terms", "received", "ended"),
    [
        (_terms(rules=False), date(2026, 3, 10), _END),
        (_terms(days=None), date(2026, 3, 10), _END),
        (_terms(end=None), date(2026, 3, 10), _END),
        (_terms(), date(2026, 4, 1), date(2026, 5, 1)),
        (_terms(), date(2026, 2, 1), date(2026, 3, 30)),
    ],
    ids=[
        "no-ccnl-notice",
        "no-days-in-the-ccnl",
        "no-training-end",
        "act-after-the-term",
        "ends-before-the-term",
    ],
)
def test_no_notice_of_the_term(
    terms: NoticeTerms, received: date, ended: date | None
) -> None:
    """The bands of the level then apply."""
    assert (
        apprentice_end_period(NoticeIndemnityEvent(received), terms, _D, ended) is None
    )


_RULES = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
_BAND = NoticeBand(levels=("4",), causes=(_D,), days=15)
_OWN = NoticeBand(levels=("4",), causes=(_D,), months=1)


@pytest.mark.parametrize(
    ("contract", "own", "expected"),
    [
        (Apprentice(8), (_OWN,), _OWN),
        (Apprentice(8), (), _BAND),
        (Permanent(), (_OWN,), _BAND),
        (FixedTerm(), (_OWN,), _BAND),
    ],
    ids=["apprentice", "no-bands-of-his-own", "kept-on", "fixed-term"],
)
def test_the_bands_of_the_contract(
    contract: Apprentice | Permanent | FixedTerm,
    own: tuple[NoticeBand, ...],
    expected: NoticeBand,
) -> None:
    """The bands of the apprentices are for a contract of apprenticeship only."""
    assert _RULES is not None
    assert _RULES.notice is not None
    rules = _RULES.notice.model_copy(
        update={"bands": (_BAND,), "apprentice_bands": own}
    )
    found = apprentice_notice(rules, contract)

    assert found is not None
    assert found.bands == (expected,)


def test_exclusion_only_withholds_the_active_apprentices_notice() -> None:
    """The ordinary rule still applies if the apprentice has been kept on."""
    work = load_ccnl("organizzazioni-allevatori-aia").work_rules
    assert work is not None
    assert work.notice is not None
    assert apprentice_notice(work.notice, Apprentice(8)) is None
    assert apprentice_notice(work.notice, Permanent()) is work.notice


def test_no_notice_in_the_ccnl_stays_none() -> None:
    """Nothing to choose from."""
    assert apprentice_notice(None, Apprentice(8)) is None


@pytest.mark.parametrize(
    ("contract", "days"),
    [(Apprentice(months_elapsed=0), 3), (Permanent(), None), (FixedTerm(), None)],
)
def test_the_notice_within_the_probation_of_an_apprentice(
    contract: Apprentice | Permanent | FixedTerm, days: int | None
) -> None:
    """FISM art. 27.5: three days, for the apprentices alone."""
    work = load_ccnl("scuole-materne-fism").work_rules
    assert work is not None
    rules = apprentice_notice(work.notice, contract)

    assert rules is not None
    own = rules.probation_notice
    assert (None if own is None else own.days) == days


@pytest.mark.parametrize(
    ("end", "first"),
    [(date(2026, 3, 30), _END), (_END, date(2026, 4, 1))],
)
def test_a_dismissal_at_the_end_of_training_takes_the_months_of_the_ccnl(
    end: date, first: date
) -> None:
    """ABI: add one month to the term itself, so both March terms end on 30 April."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    terms = terms_of(work.notice, None, end, level="3A1")

    period = apprentice_end_period(
        NoticeIndemnityEvent(date(2026, 3, 10)), terms, _D, end
    )

    assert period is not None
    assert (period.first_day, period.last_day) == (first, date(2026, 4, 30))
    assert (period.band.levels, period.band.causes) == (("3A1",), (_D,))
    assert (period.band.months, period.band.days) == (1, 0)


def _by_level(band: NoticeBand, end: date) -> NoticeTerms:
    assert _RULES is not None
    assert _RULES.notice is not None
    rules = NoticeRules(
        bands=(band,),
        apprentice_end_by_level=True,
        provenance=_RULES.notice.provenance,
    )
    seniority = SeniorityFact.since(date(2024, 4, 1), SenioritySource.EMPLOYER_RECORDS)
    return terms_of(rules, seniority, end, level="4")


def test_the_notice_by_level_uses_the_dismissal_ground() -> None:
    """The closure band gives five calendar days, from 1 to 5 April."""
    ground = DismissalGround.CLOSURE
    band = NoticeBand(levels=("4",), causes=(_D,), grounds=(ground,), days=5)
    terms = replace(_by_level(band, _END), ground=ground)

    period = apprentice_end_period(
        NoticeIndemnityEvent(date(2026, 3, 10)), terms, _D, _END
    )

    assert period is not None
    assert period.last_day == date(2026, 4, 5)


@pytest.mark.parametrize(
    ("with_holidays", "sick", "last"),
    [
        (False, False, date(2026, 4, 7)),  # Fri 3, Mon 6, Tue 7.
        (True, False, date(2026, 4, 8)),  # Skip Easter Monday 6.
        (True, True, date(2026, 4, 9)),  # Also skip sickness on Tue 7.
    ],
)
def test_working_notice_at_the_term_skips_holidays_and_suspending_absences(
    with_holidays: bool, sick: bool, last: date
) -> None:
    """Three weekdays from Good Friday, excluding the holiday and sickness."""
    end = date(2026, 4, 2)
    band = NoticeBand(levels=("4",), causes=(_D,), days=3, working_days=True)
    tuesday = date(2026, 4, 7)
    terms = replace(
        _by_level(band, end),
        holidays=load_national_holidays() if with_holidays else None,
        absences=((tuesday, tuesday),) if sick else (),
    )

    period = apprentice_end_period(
        NoticeIndemnityEvent(date(2026, 3, 10)), terms, _D, end
    )

    assert period is not None
    assert (period.first_day, period.last_day) == (date(2026, 4, 3), last)
