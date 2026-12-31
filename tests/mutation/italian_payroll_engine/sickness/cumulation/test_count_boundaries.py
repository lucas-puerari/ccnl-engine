"""Direct checks of the count and rate boundaries of cumulative sickness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock, PropertyMock

import pytest

from italian_payroll_engine.sickness.comporto.prolonged.models import (
    ProlongedBand,
    ProlongedComporto,
)
from italian_payroll_engine.sickness.cumulation.extended import rules as extended_rules
from italian_payroll_engine.sickness.cumulation.rules import (
    CcnlDay,
    CumulativeTreatment,
)
from italian_payroll_engine.sickness.integration.condition.models import (
    HospitalStayRule,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.mutation.italian_payroll_engine.sickness.cumulation.test_rules import (
    _episode,
    _treatment,
)

_START = date(2026, 3, 6)
_END = date(2026, 3, 8)
_ONE, _ZERO = Decimal(1), Decimal(0)


@pytest.mark.parametrize(
    ("count", "ended", "expected"),
    [
        (183, False, CcnlDay(False, _ONE, _ONE)),
        (184, False, CcnlDay(False, Decimal("0.80"), Decimal("0.80"), True)),
        (183, True, CcnlDay(True, _ZERO, _ZERO)),
    ],
)
def test_day_extends_only_after_the_limit_and_zeros_an_ended_term(
    count: int, ended: bool, expected: CcnlDay, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Day 183 keeps full pay; an extension day pays 80%, an expired term zero."""
    treatment = _treatment(_episode("current", _START, _END))
    cumulation = treatment.cumulation.model_copy(
        update={
            "short_absences": None,
            "reduced_uncovered_only": True,
        }
    )
    treatment = replace(treatment, cumulation=cumulation)
    extension = Mock(return_value=1)
    pay_excluded = Mock(return_value=False)
    monkeypatch.setattr(CumulativeTreatment, "comporto_count", Mock(return_value=count))
    monkeypatch.setattr(CumulativeTreatment, "paid_rate", Mock(return_value=_ONE))
    monkeypatch.setattr(
        CumulativeTreatment,
        "_fixed_term_protection_end",
        PropertyMock(return_value=_START if ended else None),
    )
    monkeypatch.setattr(extended_rules, "continuous_extension", extension)
    monkeypatch.setattr(extended_rules, "pay_excluded", pay_excluded)

    assert treatment.day(3, _END) == expected

    if count == 184:
        extension.assert_called_once_with(treatment, _END, 183)
        pay_excluded.assert_called_once_with(treatment, _END)
    else:
        extension.assert_not_called()
        pay_excluded.assert_not_called()


def test_appointment_and_excluded_hospital_use_the_same_inclusive_window() -> None:
    """Two four-hour appointments give one day; the working Friday stay cancels out."""
    first, thursday = date(2026, 3, 4), date(2026, 3, 5)
    visits = (
        SicknessEpisode("first", first, first, medical_visit_hours=Decimal(4)),
        SicknessEpisode("second", thursday, thursday, medical_visit_hours=Decimal(4)),
    )
    stay = SicknessEpisode("stay", _START, _END, hospital_stays=((_START, _END),))
    treatment = _treatment(stay, *visits)
    treatment = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(
            update={
                "medical_visit_hours_per_day": Decimal(8),
                "working_days": True,
                "hospital_excluded_from_counts": True,
            }
        ),
    )

    assert treatment._sick_days_from(first, _END) == 1


@pytest.mark.parametrize(
    ("mode", "limit"), [("none", 0), ("one-illness", 10), ("window-edge", 0)]
)
def test_prolonged_protection_counts_prior_illness_at_the_window_boundary(
    mode: str, limit: int
) -> None:
    """An isolated illness can qualify; a short one in the window prevents it."""
    # The three-year window of 6 March 2026 starts on 7 March 2023.
    older = date(2023, 3, 7)
    before = (_episode("old", older, older),) if mode == "window-edge" else ()
    treatment = _treatment(_episode("current", _START, _START), *before)
    prolonged = ProlongedComporto(
        long_illness_days=2,
        single_return_days=1,
        bands=(
            ProlongedBand(seniority_months_from=0, comporto_days=10),
            ProlongedBand(seniority_months_from=1, comporto_days=20),
        ),
    )
    treatment = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(
            update={
                "prolonged": None if mode == "none" else prolonged,
            }
        ),
    )
    assert treatment.prolonged_limit() == limit


@pytest.mark.parametrize("count_day_by_day", [False, True])
def test_first_reduced_subtracts_the_chain_and_does_not_count_past_the_end(
    *, count_day_by_day: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A chain with two used days reaches a three-day cap after one more day."""
    previous = _episode("old", date(2026, 3, 2), date(2026, 3, 3))
    treatment = _treatment(_episode("current", _START, _END), previous)
    treatment = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(
            update={"working_days": count_day_by_day}
        ),
    )
    count = Mock(return_value=3)
    monkeypatch.setattr(CumulativeTreatment, "chain_days", count)
    monkeypatch.setattr(CumulativeTreatment, "full_pay_limit", Mock(return_value=3))

    result = treatment.first_reduced()

    assert result == date(2026, 3, 9 if count_day_by_day else 7)
    assert [call.args[0] for call in count.call_args_list] == (
        [_START, date(2026, 3, 7), _END] if count_day_by_day else []
    )


def test_first_day_in_a_qualifying_stay_is_already_paid_in_full() -> None:
    """A three-day stay qualifies; the first two days keep full pay."""
    episode = SicknessEpisode("stay", _START, _END, hospital_stays=((_START, _END),))
    treatment = _treatment(episode)
    treatment = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(
            update={
                "hospital_stay": HospitalStayRule(more_than_days=2, max_full_days=2),
            }
        ),
    )
    rate = Decimal("0.80")
    assert (treatment._hospital(_START, rate), treatment._hospital(_END, rate)) == (
        _ONE,
        rate,
    )


@pytest.mark.parametrize(
    ("window", "over_chain", "expected"),
    [(None, False, 5), (10, True, 5), (10, False, 2)],
)
def test_chain_is_clipped_only_when_the_band_uses_a_window(
    window: int | None, over_chain: bool, expected: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The chain's five days can survive a two-day window count."""
    treatment = _treatment(_episode("current", _START, _END))
    band = treatment.band.model_copy(update={"window_days": window})
    treatment = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(
            update={"comporto_over_chain": over_chain, "bands": (band,)}
        ),
    )
    monkeypatch.setattr(CumulativeTreatment, "window_days", Mock(return_value=2))

    assert treatment._within_window(5, _END) == expected


def test_unknown_seniority_does_not_earn_the_one_month_band() -> None:
    """Absent seniority stays in band zero, even when the next begins at one."""
    treatment = _treatment(_episode("current", _START, _END))
    first, second = treatment.cumulation.bands
    bands = (first, second.model_copy(update={"seniority_months_from": 1}))
    treatment = replace(
        treatment, cumulation=treatment.cumulation.model_copy(update={"bands": bands})
    )
    assert treatment.band_on(_START) == first
