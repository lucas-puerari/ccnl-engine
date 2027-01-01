"""An illness INPS does not recognise: no INPS indemnity is advanced.

INPS rules of the tests: waiting period of three days, 50% on days 4-20,
66.66% on days 21-180, at most 180 paid days per calendar year.  Without
the recognition (``inps_recognized=False``) INPS pays nothing: the day
keeps the employer part of the CCNL treatment (target less the INPS band
it would have paid) and no INPS share; an employer share that requires the
recognition is not paid.  An unknown recognition keeps the INPS share.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.day.annual.rules import InpsDays
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.recognition.rules import (
    denied_day,
    recognised_share,
    unrecognised,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind, _Day, classify_days
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.band.models import (
    IndemnityAdditions,
    SicknessDayBand,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

_HALF = Decimal("0.50")
_TWO_THIRDS = Decimal("0.6666")
_ONE = Decimal(1)
_ZERO = Decimal(0)
_SHARE = Decimal("0.28")
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[
        SickPayBand(day_from=4, day_to=20, rate=_HALF),
        SickPayBand(day_from=21, day_to=180, rate=_TWO_THIRDS),
    ],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)
_FULL = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)
_EIGHTY = SicknessRules(
    carenza_integration_rate=_ONE, full_pay_integration_rate=Decimal("0.8")
)
_WITH_SHARE = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ZERO,
    employer_share=_SHARE,
)
_SPAN = (date(2026, 3, 2), date(2026, 3, 23))


def _rules(ccnl: SicknessRules = _FULL) -> SickPayRules:
    return SickPayRules(inps=_INPS, inps_cover=True, ccnl=ccnl)


def _episode(
    recognized: bool | None,
    episode_id: str = "a",
    span: tuple[date, date] = _SPAN,
) -> SicknessEpisode:
    return SicknessEpisode(episode_id, *span, inps_recognized=recognized)


def _rates(
    recognized: bool | None,
    ccnl: SicknessRules = _FULL,
    history: SicknessHistory | None = None,
    span: tuple[date, date] = _SPAN,
) -> list[tuple[SickDayKind, Decimal, Decimal]]:
    episode = _episode(recognized, "b" if history else "a", span)
    segments = classify_days(episode, span, history or SicknessHistory(), _rules(ccnl))
    return [(s.kind, s.inps_rate, s.worker_rate) for s in segments]


@pytest.mark.parametrize("recognized", [True, None])
def test_a_recognised_or_unknown_illness_keeps_the_inps_share(
    recognized: bool | None,
) -> None:
    """Days 4-20 at INPS 50%, days 21-22 at 66.66%, the CCNL tops up to 100%."""
    assert _rates(recognized) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _HALF, _ONE),
        (SickDayKind.INDEMNIFIED, _TWO_THIRDS, _ONE),
    ]


def test_an_unrecognised_illness_advances_no_inps_share() -> None:
    """INPS pays nothing; the employer pays its own integration only."""
    assert _rates(False) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _ZERO, _HALF),
        (SickDayKind.INDEMNIFIED, _ZERO, _ONE - _TWO_THIRDS),
    ]


def test_a_target_equal_to_inps_leaves_nothing_without_recognition() -> None:
    """Pubblici esercizi art. 190: 80% from INPS, the employer adds nothing."""
    eighty = Decimal("0.8")
    assert _rates(None, _EIGHTY)[1:] == [
        (SickDayKind.INDEMNIFIED, _HALF, eighty),
        (SickDayKind.INDEMNIFIED, _TWO_THIRDS, eighty),
    ]
    assert _rates(False, _EIGHTY)[1:] == [
        (SickDayKind.INDEMNIFIED, _ZERO, eighty - _HALF),
        (SickDayKind.INDEMNIFIED, _ZERO, eighty - _TWO_THIRDS),
    ]


@pytest.mark.parametrize(
    ("recognized", "days_4_20", "days_21_on"),
    [
        (True, (_HALF, _HALF + _SHARE), (_TWO_THIRDS, _TWO_THIRDS + _SHARE)),
        (None, (_HALF, _HALF), (_TWO_THIRDS, _TWO_THIRDS)),
        (False, (_ZERO, _ZERO), None),
    ],
)
def test_the_employer_share_follows_the_recognition(
    recognized: bool | None,
    days_4_20: tuple[Decimal, Decimal],
    days_21_on: tuple[Decimal, Decimal] | None,
) -> None:
    """Art. 250 c. 3: the 28% only when INPS recognizes; no INPS share if not.

    Without the recognition days 4-22 are one unpaid segment.
    """
    expected = [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, *days_4_20),
    ]
    if days_21_on is not None:
        expected.append((SickDayKind.INDEMNIFIED, *days_21_on))
    assert _rates(recognized, _WITH_SHARE) == expected


_YEAR = (date(2026, 1, 1), date(2026, 6, 29))
_JULY = (date(2026, 7, 10), date(2026, 7, 20))


@pytest.mark.parametrize("recognized", [True, None])
def test_recognised_days_use_up_the_inps_year(recognized: bool | None) -> None:
    """180 sick days in January-June leave none for the July episode."""
    history = SicknessHistory((_episode(recognized, "a", _YEAR),))
    assert _rates(True, history=history, span=_JULY) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _ZERO, _ONE),
    ]


def test_unrecognised_days_leave_the_inps_year_untouched() -> None:
    """INPS recognised none of the 180 days: the July episode has its full band."""
    history = SicknessHistory((_episode(False, "a", _YEAR),))
    assert _rates(True, history=history, span=_JULY) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _HALF, _ONE),
    ]


def test_past_the_inps_year_the_employer_pays_the_target_either_way() -> None:
    """With the year's INPS days used up, the target is the employer's alone."""
    history = SicknessHistory((_episode(True, "a", _YEAR),))
    assert _rates(False, history=history, span=_JULY) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _ZERO, _ONE),
    ]


def test_a_denied_episode_counts_its_days_apart() -> None:
    """Its days read the paid INPS days, add to none, and carry over walks."""
    days = InpsDays(used={2026: 178})
    day = date(2026, 7, 1)
    denied = days.apart("a")
    assert denied.take(day, 180)
    assert days.used == {2026: 178}
    assert days.denied == {"a": {2026: 1}}
    assert days.apart("a").take(day, 180)
    assert not days.apart("a").take(day, 180)
    assert days.apart("b").take(day, 180)
    assert days.apart("b").take(date(2027, 1, 1), 1)
    assert days.denied == {"a": {2026: 2}, "b": {2026: 1, 2027: 1}}
    assert days.take(day, 180)
    assert days.apart("c").take(day, 180)
    assert not days.apart("c").take(day, 180)
    assert denied.short_term is days.short_term
    assert denied.employer_share is days.employer_share
    assert denied.exhausted is days.exhausted
    assert denied.restarts is days.restarts


@pytest.mark.parametrize(
    ("recognized", "denied", "share"),
    [(True, False, _SHARE), (None, False, _ZERO), (False, True, _ZERO)],
)
def test_the_recognition_rules(
    recognized: bool | None, *, denied: bool, share: Decimal
) -> None:
    """Only a denial marks the rules; a share needs the recognition."""
    rules = recognised_share(_rules(_WITH_SHARE), _episode(recognized))
    assert rules.inps_denied is denied
    assert rules.ccnl.employer_share == share
    plain = recognised_share(_rules(), _episode(recognized))
    assert plain.inps_denied is denied
    assert plain.ccnl.employer_share is None
    if recognized is not False:
        assert plain is _rules() or plain == _rules()


def test_the_rules_are_recognised_by_default() -> None:
    """A rule set states no denial unless an episode says so."""
    assert _rules().inps_denied is False


def test_unrecognised_moves_no_inps_share_to_the_employer() -> None:
    """The INPS rate goes, the employer part stays, INPS pays nothing direct."""
    day = _Day(SickDayKind.INDEMNIFIED, _HALF, _ONE, True, _SHARE)
    assert unrecognised(day) == _Day(
        SickDayKind.INDEMNIFIED, _ZERO, _HALF, False, _SHARE
    )
    carenza = _Day(SickDayKind.CARENZA, _ZERO, _ONE)
    assert unrecognised(carenza) == carenza


_CONDITIONAL = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=Decimal("0.75"),
    carenza_first_day_min_days=3,
    integration_follows_indemnity=True,
)
_THREE_QUARTERS = Decimal("0.75")
_WEDNESDAY = date(2026, 3, 4)


def test_the_integration_can_need_the_recognition() -> None:
    """Turismo art. 228 cc. 4-5: days 2 and 3 only without the recognition.

    2-23 March: recognised, the whole waiting period and 75%; denied, the
    first day is the worker's and nothing is owed from day 4.
    """
    for recognized in (True, None):
        assert _rates(recognized, _CONDITIONAL) == [
            (SickDayKind.CARENZA, _ZERO, _ONE),
            (SickDayKind.INDEMNIFIED, _HALF, _THREE_QUARTERS),
            (SickDayKind.INDEMNIFIED, _TWO_THIRDS, _THREE_QUARTERS),
        ]
    assert _rates(False, _CONDITIONAL) == [
        (SickDayKind.CARENZA, _ZERO, _ZERO),
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _ZERO, _ZERO),
    ]


def test_the_first_day_is_paid_where_the_ccnl_sets_no_length_for_it() -> None:
    """Without the clause on the first waiting day the three are paid."""
    rules = _CONDITIONAL.model_copy(update={"carenza_first_day_min_days": None})
    assert _rates(False, rules) == [
        (SickDayKind.CARENZA, _ZERO, _ONE),
        (SickDayKind.INDEMNIFIED, _ZERO, _ZERO),
    ]


def test_the_waiting_days_can_need_the_recognition_too() -> None:
    """Turismo Confesercenti art. 412 c. 2: a denial leaves the employer nothing."""
    rules = _CONDITIONAL.model_copy(
        update={
            "carenza_first_day_min_days": None,
            "waiting_days_follow_indemnity": True,
        }
    )
    assert _rates(False, rules) == [
        (SickDayKind.CARENZA, _ZERO, _ZERO),
        (SickDayKind.INDEMNIFIED, _ZERO, _ZERO),
    ]
    assert _rates(True, rules)[0] == (SickDayKind.CARENZA, _ZERO, _ONE)
    assert SicknessRules.model_fields["waiting_days_follow_indemnity"].default is False


@pytest.mark.parametrize(
    ("index", "holiday", "treated", "worker"),
    [
        (4, True, (_HALF, _ONE), _ONE),
        (1, True, (_ZERO, _ONE), _ONE),
        (1, False, (_ZERO, _ONE), _ZERO),
        (3, False, (_ZERO, _ONE), _ONE),
        (4, False, (_ZERO, _ONE), _ZERO),
        (190, True, (_HALF, _HALF), _ZERO),
    ],
    ids=[
        "holiday",
        "holiday-first-day",
        "first-day",
        "third-day",
        "fourth-day",
        "holiday-beyond-comporto",
    ],
)
def test_a_holiday_is_paid_whole_in_a_denied_illness(
    index: int, *, holiday: bool, treated: tuple[Decimal, Decimal], worker: Decimal
) -> None:
    """Art. 127 c. 4: a day of pay, not an integration, whatever INPS says."""
    rules = replace(
        _rules(_CONDITIONAL),
        holidays=frozenset({_WEDNESDAY} if holiday else ()),
        inps_denied=True,
    )
    day = _Day(SickDayKind.INDEMNIFIED, *treated, True, _SHARE)
    assert denied_day(day, index, _WEDNESDAY, rules) == _Day(
        SickDayKind.INDEMNIFIED, _ZERO, worker, False, _SHARE
    )


@pytest.mark.parametrize(
    ("cover", "worker"),
    [(False, _ONE), (None, _ZERO), (True, _ZERO)],
    ids=["not-insured", "not-known", "insured"],
)
def test_a_worker_inps_does_not_insure_has_nothing_denied(
    cover: bool | None, worker: Decimal
) -> None:
    """The impiegati of the industry: the fourth day stays paid."""
    rules = replace(_rules(_CONDITIONAL), inps_cover=cover, inps_denied=True)
    day = _Day(SickDayKind.INDEMNIFIED, _ZERO, _ONE)
    assert denied_day(day, 4, _WEDNESDAY, rules).worker_rate == worker


def test_a_ccnl_without_the_clause_keeps_the_employer_part() -> None:
    """The holiday and the first day change nothing there."""
    rules = replace(_rules(), holidays=frozenset({_WEDNESDAY}), inps_denied=True)
    day = _Day(SickDayKind.INDEMNIFIED, _HALF, _ONE)
    assert denied_day(day, 1, _WEDNESDAY, rules) == unrecognised(day)
    assert SicknessRules.model_fields["integration_follows_indemnity"].default is False


_MISSING = RuleProvenance(status=ProvenanceStatus.MISSING)
_PLAIN_HOLIDAY = SicknessHoliday(rate=_ONE, provenance=_MISSING)
_WHOLE_HOLIDAY = SicknessHoliday(rate=_ONE, when_denied="whole", provenance=_MISSING)


@pytest.mark.parametrize(
    ("target", "holiday", "treated", "worker"),
    [
        (_WHOLE_HOLIDAY, True, (_HALF, _ONE), _ONE),
        (_WHOLE_HOLIDAY, False, (_HALF, _ONE), _HALF),
        (_PLAIN_HOLIDAY, True, (_HALF, _ONE), _HALF),
        (_WHOLE_HOLIDAY, True, (_HALF, _HALF), _ZERO),
    ],
    ids=["whole", "ordinary-day", "unmarked-clause", "beyond-comporto"],
)
def test_a_holiday_clause_can_owe_the_whole_day_of_a_denied_illness(
    target: SicknessHoliday,
    *,
    holiday: bool,
    treated: tuple[Decimal, Decimal],
    worker: Decimal,
) -> None:
    """FIPE art. 131 c. 4: a day of pay on the holiday, the rest as before."""
    ccnl = _FULL.model_copy(update={"holiday": target})
    rules = replace(
        _rules(ccnl),
        holidays=frozenset({_WEDNESDAY} if holiday else ()),
        inps_denied=True,
    )
    day = _Day(SickDayKind.INDEMNIFIED, *treated, True, _SHARE)
    assert denied_day(day, 4, _WEDNESDAY, rules) == _Day(
        SickDayKind.INDEMNIFIED, _ZERO, worker, False, _SHARE
    )


def test_a_denial_leaves_no_rate_below_the_indemnity() -> None:
    """INPS pays nothing: the employer part of a half pay below it is nothing."""
    day = _Day(SickDayKind.INDEMNIFIED, _TWO_THIRDS, _TWO_THIRDS, True, ccnl_rate=_HALF)
    assert unrecognised(day) == _Day(SickDayKind.INDEMNIFIED, _ZERO, _ZERO)


def test_a_recognised_illness_takes_the_additions_to_the_indemnity() -> None:
    """The additions are owed on a day INPS has recognised."""
    additions = IndemnityAdditions(
        bands=(SicknessDayBand(day_from=1, day_until=None, integration_rate=_SHARE),),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    rules = replace(_rules(), indemnity_additions=additions)

    found = recognised_share(rules, _episode(True))

    assert found == replace(rules, additions_recognised=True)
