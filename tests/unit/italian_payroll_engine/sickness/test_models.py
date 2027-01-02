"""Sickness episodes and the episodes earlier runs recorded."""

from __future__ import annotations

from copy import copy
from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.validators import validate_episode

_A = SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 11))
_FIRST, _LAST = _A.started_on, _A.ended_on
_BEFORE, _AFTER = date(2026, 2, 1), date(2026, 2, 12)
_MIDDLE = date(2026, 2, 5)
_NOT_DATE = datetime(2026, 2, 5, tzinfo=UTC)


class TestEpisode:
    """An episode is an interval of illness with a stable id."""

    @pytest.mark.parametrize(
        ("kwargs", "field"),
        [
            ({"episode_id": " "}, "SicknessEpisode.episode_id"),
            (
                {"started_on": datetime(2026, 2, 2, tzinfo=UTC)},
                "SicknessEpisode.started_on",
            ),
            ({"ended_on": date(2026, 2, 1)}, "SicknessEpisode.ended_on"),
            ({"relapse_of": "a"}, "SicknessEpisode.relapse_of"),
            ({"relapse_of": ""}, "SicknessEpisode.relapse_of"),
            ({"short_absence_exempt": 1}, "SicknessEpisode.short_absence_exempt"),
            (
                {"unjustified_absence_hours_before": Decimal(-1)},
                "SicknessEpisode.unjustified_absence_hours_before",
            ),
            (
                {"unjustified_absence_hours_before": 8},
                "SicknessEpisode.unjustified_absence_hours_before",
            ),
            (
                {"wage_guarantee_net": Decimal("-0.01")},
                "SicknessEpisode.wage_guarantee_net",
            ),
            ({"wage_guarantee_net": 1700}, "SicknessEpisode.wage_guarantee_net"),
            ({"ended_on": _NOT_DATE}, "SicknessEpisode.ended_on"),
            ({"certified_until": _MIDDLE}, "SicknessEpisode.certified_until"),
            ({"certified_until": _NOT_DATE}, "SicknessEpisode.certified_until"),
            (
                {"same_episode_certified_on": _NOT_DATE},
                "SicknessEpisode.same_episode_certified_on",
            ),
            (
                {"medical_visit_hours": Decimal(1)},
                "SicknessEpisode.medical_visit_hours",
            ),
            (
                {"medical_visit_hours": Decimal(0), "ended_on": _FIRST},
                "SicknessEpisode.medical_visit_hours",
            ),
            *[
                ({name: 0}, f"SicknessEpisode.{name}")
                for name in (
                    "thermal_cure",
                    "inps_recognized",
                    "during_notice",
                    "in_wage_guarantee",
                    "serious_illness",
                    "service_cause",
                    "intensive_support_disability_illness",
                    "periodic_check",
                    "has_dependants",
                )
            ],
            *[
                (
                    {"contractual_daily_wage_by_year": bad},
                    "SicknessEpisode.contractual_daily_wage_by_year",
                )
                for bad in (
                    [(2026, Decimal(1))],
                    {True: Decimal(1)},
                    {2026: 1},
                    {2026: Decimal("NaN")},
                    {2026: Decimal(-1)},
                )
            ],
            *[
                ({name: Decimal("-0.01")}, f"SicknessEpisode.{name}")
                for name in (
                    "prior_normal_net_monthly_pay",
                    "waiting_monthly_global_addition",
                )
            ],
            (
                {"prior_inps_days_in_year": -1},
                "SicknessEpisode.prior_inps_days_in_year",
            ),
            (
                {"prior_inps_days_in_year": 367},
                "SicknessEpisode.prior_inps_days_in_year",
            ),
            ({"dependants": -1}, "SicknessEpisode.dependants"),
            ({"dependants": "3"}, "SicknessEpisode.dependants"),
            ({"daily_contributions": -1}, "SicknessEpisode.daily_contributions"),
            ({"daily_contributions": 1001}, "SicknessEpisode.daily_contributions"),
            ({"prior_worked_days": -1}, "SicknessEpisode.prior_worked_days"),
            ({"prior_worked_days": 367}, "SicknessEpisode.prior_worked_days"),
            (
                {"continuous_work_days_before": -1},
                "SicknessEpisode.continuous_work_days_before",
            ),
            (
                {"serious_illness_kind": "unspecified"},
                "SicknessEpisode.serious_illness_kind",
            ),
            *[
                (
                    {"excluded_comporto_days": bad},
                    "SicknessEpisode.excluded_comporto_days",
                )
                for bad in ((_BEFORE,), (_AFTER,), (_FIRST, _FIRST), (_NOT_DATE,))
            ],
            *[
                ({"hospital_stays": (bad,)}, "SicknessEpisode.hospital_stays")
                for bad in (
                    (_BEFORE, _FIRST),
                    (_LAST, _AFTER),
                    (_MIDDLE, _FIRST),
                    (_NOT_DATE, _LAST),
                    (_FIRST, _NOT_DATE),
                )
            ],
            *[
                (
                    {"hospital_stays": ((_FIRST, _MIDDLE),), "convalescence": (bad,)},
                    "SicknessEpisode.convalescence",
                )
                for bad in (
                    (_MIDDLE, _LAST),
                    (date(2026, 2, 7), _LAST),
                    (date(2026, 2, 6), _AFTER),
                    (date(2026, 2, 6), _MIDDLE),
                    (_NOT_DATE, _LAST),
                    (date(2026, 2, 6), _NOT_DATE),
                )
            ],
            ({"missed_check_on": _NOT_DATE}, "SicknessEpisode.missed_check_on"),
            ({"missed_check_on": _BEFORE}, "SicknessEpisode.missed_check_on"),
            ({"missed_check_on": _AFTER}, "SicknessEpisode.missed_check_on"),
            ({"checked_until": _FIRST}, "SicknessEpisode.checked_until"),
            (
                {"checked_until": _MIDDLE, "missed_check_on": _MIDDLE},
                "SicknessEpisode.checked_until",
            ),
            (
                {"checked_until": _LAST, "missed_check_on": _MIDDLE},
                "SicknessEpisode.checked_until",
            ),
            (
                {"checked_until": _BEFORE, "missed_check_on": _MIDDLE},
                "SicknessEpisode.checked_until",
            ),
            ({"inps_base": Decimal(1)}, "SicknessEpisode.inps_base"),
            ({"agricultural_days": 10}, "SicknessEpisode.agricultural_days"),
        ],
    )
    def test_invalid_episode_is_rejected(
        self, kwargs: dict[str, object], field: str
    ) -> None:
        """All malformed facts are rejected by the direct validator."""
        episode = copy(_A)
        vars(episode).update(kwargs)
        with pytest.raises(InvalidInputError) as raised:
            validate_episode(episode)
        assert (raised.value.code, raised.value.field, raised.value.feature) == (
            "invalid_input",
            field,
            "sickness",
        )

    def test_inclusive_dates_and_numeric_boundaries(self) -> None:
        """Facts on each endpoint and stated zero amounts remain valid."""
        validate_episode(
            SicknessEpisode(
                "long",
                _FIRST,
                _LAST,
                relapse_of="earlier",
                certified_until=_LAST,
                same_episode_certified_on=_FIRST,
                hospital_stays=((_FIRST, _MIDDLE), (_LAST, _LAST)),
                convalescence=((date(2026, 2, 6), date(2026, 2, 6)),),
                checked_until=_FIRST,
                missed_check_on=_LAST,
                excluded_comporto_days=(_FIRST, _LAST),
                daily_contributions=1000,
                prior_worked_days=366,
                contractual_daily_wage_by_year={2026: Decimal(0)},
                unjustified_absence_hours_before=Decimal(0),
                wage_guarantee_net=Decimal(0),
                prior_normal_net_monthly_pay=Decimal(0),
                waiting_monthly_global_addition=Decimal(0),
                prior_inps_days_in_year=366,
                inps_base=InpsSicknessBase(Decimal(1200), Decimal(0)),
                inps_recognized=False,
                short_absence_exempt=False,
                during_notice=False,
                in_wage_guarantee=False,
                serious_illness=False,
                service_cause=False,
                intensive_support_disability_illness=False,
                periodic_check=False,
                has_dependants=False,
                dependants=0,
            )
        )
        validate_episode(
            SicknessEpisode(
                "visit",
                _LAST,
                _LAST,
                medical_visit_hours=Decimal(".5"),
                daily_contributions=0,
                prior_worked_days=0,
                prior_inps_days_in_year=0,
            )
        )

    def test_days_and_event_date(self) -> None:
        """2 to 11 February is ten days; the event date is the first."""
        assert _A.days == 10
        assert _A.event_date == date(2026, 2, 2)

    def test_within_clips_to_the_interval(self) -> None:
        """The days of February 2026, and none of March."""
        assert _A.within(date(2026, 2, 5), date(2026, 2, 28)) == (
            date(2026, 2, 5),
            date(2026, 2, 11),
        )
        assert _A.within(date(2026, 3, 1), date(2026, 3, 31)) is None

    def test_through_and_before_cut_the_episode(self) -> None:
        """Cut at 5 February, before 5 February, before its start."""
        assert _A.through(date(2026, 2, 5)).ended_on == date(2026, 2, 5)
        whole = _A.through(date(2026, 2, 28))
        assert (whole.ended_on, whole.certified_until) == (_A.ended_on, _A.ended_on)
        before = _A.before(date(2026, 2, 5))
        assert before is not None
        assert before.ended_on == date(2026, 2, 4)
        assert _A.before(date(2026, 2, 2)) is None

    @pytest.mark.parametrize("keep_check", [True, False])
    def test_cut_keeps_only_hospital_and_check_facts_known_by_that_day(
        self, keep_check: bool
    ) -> None:
        """The cut includes the first day of a stay and a check on that day."""
        checked = date(2026, 2, 3)
        episode = replace(
            _A,
            hospital_stays=((_MIDDLE, _LAST),),
            excluded_comporto_days=(_MIDDLE, _LAST),
            checked_until=checked,
            missed_check_on=_MIDDLE if keep_check else _LAST,
        )
        cut = episode.through(_MIDDLE)
        assert (cut.ended_on, cut.certified_until) == (_MIDDLE, _LAST)
        assert (cut.hospital_stays, cut.excluded_comporto_days) == (
            ((_MIDDLE, _MIDDLE),),
            (_MIDDLE,),
        )
        assert (cut.checked_until, cut.missed_check_on) == (
            (checked, _MIDDLE) if keep_check else (None, None)
        )

    def test_long_stay_counts_the_admission_day(self) -> None:
        """Three earlier inpatient days plus the new admission give four."""
        admission = date(2026, 2, 9)
        episode = replace(
            _A, hospital_stays=((_FIRST, date(2026, 2, 4)), (admission, _LAST))
        )
        assert episode.long_stay_days(2, admission) == 4
        assert episode.long_stay_days(2, _LAST) == 6
        assert episode.long_stay_days(2, _MIDDLE) == 0


class TestHistory:
    """Recorded episodes chain relapses and reject contradictions."""

    def test_relapse_offset_is_the_chain_length(self) -> None:
        """Episode b continues a (10 days), c continues b (3 days): offset 13."""
        b = SicknessEpisode("b", date(2026, 3, 2), date(2026, 3, 4), "a")
        c = SicknessEpisode("c", date(2026, 3, 20), date(2026, 3, 21), "b")
        history = SicknessHistory((_A, b))
        assert history.offset(_A) == 0
        assert history.offset(c) == 13

    def test_relapse_of_an_unrecorded_episode_is_rejected(self) -> None:
        """The episode it continues must be recorded and earlier."""
        orphan = SicknessEpisode("b", date(2026, 3, 2), date(2026, 3, 4), "z")
        earlier = SicknessEpisode("b", date(2026, 1, 2), date(2026, 1, 4), "a")
        same_day = SicknessEpisode("b", _FIRST, _LAST, "a")
        for episode in (orphan, earlier, same_day):
            with pytest.raises(InvalidInputError) as raised:
                SicknessHistory((_A,)).offset(episode)
            assert (raised.value.field, raised.value.feature) == (
                "SicknessEpisode.relapse_of",
                "sickness",
            )
            assert str(raised.value) == (
                f"episode 'b' continues '{episode.relapse_of}', "
                "which no earlier run recorded"
            )

    def test_check_rejects_a_moved_start_or_an_overlap(self) -> None:
        """The same id from another day, or another episode on its days."""
        history = SicknessHistory((_A,))
        moved = SicknessEpisode("a", date(2026, 2, 3), date(2026, 2, 11))
        overlap = SicknessEpisode("b", date(2026, 2, 10), date(2026, 2, 20))
        for episode, message in (
            (moved, "episode 'a' was recorded from 2026-02-02, not 2026-02-03"),
            (overlap, "episode 'b' overlaps recorded episode 'a'"),
        ):
            with pytest.raises(InvalidInputError) as raised:
                history.check(episode)
            assert (raised.value.field, raised.value.feature) == (
                "SicknessEpisode.started_on",
                "sickness",
            )
            assert str(raised.value) == message
        history.check(SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 20)))

    def test_check_rejects_days_already_paid(self) -> None:
        """Recorded through 11 February, the episode cannot pay 11 February."""
        history = SicknessHistory((_A,))
        longer = SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 20))
        with pytest.raises(InvalidInputError) as raised:
            history.check(longer, date(2026, 2, 11))
        assert (raised.value.field, raised.value.feature) == (
            "SicknessEpisode.ended_on",
            "sickness",
        )
        assert str(raised.value) == (
            "episode 'a' was already paid through 2026-02-11, on or after 2026-02-11"
        )
        history.check(longer, date(2026, 2, 12))

    def test_with_episode_replaces_and_orders(self) -> None:
        """An extended episode replaces its record; episodes stay in order."""
        early = SicknessEpisode("z", date(2026, 1, 5), date(2026, 1, 6))
        longer = SicknessEpisode("a", date(2026, 2, 2), date(2026, 2, 20))
        history = SicknessHistory((_A,))
        assert history.with_episode(longer) == (longer,)
        assert history.with_episode(early) == (early, _A)
        same_day = SicknessEpisode("other", _FIRST, _LAST)
        assert SicknessHistory((early, same_day, _A)).earlier(_A) == (early,)

    def test_chain_days_count_only_later_descendants(self) -> None:
        """The chain is 10 + 3 + 2; neither the same start nor an unrelated day adds."""
        b = SicknessEpisode("b", date(2026, 3, 2), date(2026, 3, 4), "a")
        c = SicknessEpisode("c", date(2026, 3, 20), date(2026, 3, 21), "b")
        same = SicknessEpisode("same", _FIRST, _FIRST, "a")
        other = SicknessEpisode("other", _AFTER, _AFTER)
        assert SicknessHistory((c, other, same, b)).chain_days(_A) == 15


def test_an_inps_base_of_another_type_is_rejected() -> None:
    """The base of the month before is an InpsSicknessBase."""
    with pytest.raises(InvalidInputError, match="inps_base"):
        SicknessEpisode(
            "E",
            date(2026, 3, 9),
            date(2026, 3, 13),
            inps_base=Decimal(1),  # type: ignore[arg-type]
        )
