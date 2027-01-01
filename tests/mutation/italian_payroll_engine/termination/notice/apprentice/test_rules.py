"""The notice of a withdrawal at the end of an apprenticeship, on stub terms."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.termination.notice.apprentice.rules import (
    apprentice_end_period,
    apprentice_notice,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand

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


def test_a_dismissal_at_the_end_of_training_takes_the_months_of_the_ccnl() -> None:
    """ABI: one month from 1 April, so to 30 April."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    terms = cast(
        "NoticeTerms",
        SimpleNamespace(
            rules=work.notice,
            training_ended_on=_END,
            level="3A1",
            week_days=None,
            holidays=None,
            absences=(),
        ),
    )

    period = apprentice_end_period(
        NoticeIndemnityEvent(date(2026, 3, 10)), terms, _D, _END
    )

    assert period is not None
    assert (period.first_day, period.last_day) == (date(2026, 4, 1), date(2026, 4, 30))
    assert (period.band.levels, period.band.causes) == (("3A1",), (_D,))
    assert (period.band.months, period.band.days) == (1, 0)
