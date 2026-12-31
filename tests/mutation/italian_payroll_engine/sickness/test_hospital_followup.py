"""Direct checks of the hospital clocks and separate daily allowance."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule
from italian_payroll_engine.sickness.cumulation.events.rules import hospital_left_out
from italian_payroll_engine.sickness.cumulation.exclusions.rules import (
    CountExclusions,
    excluded_days,
    therapy_in_full,
)
from italian_payroll_engine.sickness.cumulation.extended.rules import (
    continuous_extension,
)
from italian_payroll_engine.sickness.cumulation.restart.annual.rules import (
    annual_restart_counts,
)
from italian_payroll_engine.sickness.cumulation.restart.rules import (
    hospital_restart_dates,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.pay.site_allowance.hospital.rules import (
    hospital_daily_allowance,
)
from italian_payroll_engine.sickness.pay.site_allowance.models import (
    HospitalDailyAllowance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_FIRST = date(2026, 1, 1)
_D = timedelta(days=1)
_ZERO = Decimal(0)
_ONE = Decimal(1)
_HALF = Decimal("0.5")
_PROVENANCE = RuleProvenance.model_validate({"status": "missing"})
_CUMULATION = SicknessCumulation(
    window_years=3,
    reduced_integration_rate=_HALF,
    bands=(
        SicknessSeniorityBand(
            seniority_months_from=0, full_pay_days=4, comporto_days=30
        ),
    ),
)
_RULES = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)


def _days(first: date, last: date) -> int:
    return (last - first).days + 1


def test_day_of_restart_is_inside_a_stay() -> None:
    """The third day qualifies only for a stay that actually reaches it."""
    first, last = _FIRST, _FIRST + 8 * _D
    episode = SicknessEpisode(
        "stay", first, last, hospital_stays=((first, first + _D), (last - 2 * _D, last))
    )
    assert hospital_restart_dates(episode, 3) == {last}
    assert not hospital_restart_dates(SicknessEpisode("plain", first, last), 3)


@pytest.mark.parametrize(
    ("start", "first_count"), [(date(2026, 7, 5), 1), (date(2026, 3, 5), 5)]
)
def test_restarts_respect_calendar_year_cap(start: date, first_count: int) -> None:
    """A reset changes the chain but cannot create extra full-pay days."""
    model = _CUMULATION.model_copy(
        update={
            "restart_after_well_months": 6,
            "restart_after_full_pay_months": 12,
            "hospital_restart_day": 2,
            "bands": (
                _CUMULATION.bands[0].model_copy(update={"annual_full_pay_days": 6}),
            ),
        }
    )
    prior = SicknessEpisode("prior", _FIRST, _FIRST + 3 * _D)
    current = SicknessEpisode(
        "current", start, start + 3 * _D, hospital_stays=((start, start + 2 * _D),)
    )
    counts = annual_restart_counts(
        CumulativeTreatment(_RULES, model, current, (prior,))
    )
    assert counts[start] == first_count
    assert counts[start + _D] == 1
    assert counts[start + 3 * _D] == (6 if first_count == 1 else 5)


@pytest.mark.parametrize(
    ("gap", "fixed", "extra"), [(20, False, 120), (70, False, 0), (20, True, 0)]
)
def test_extension_accepts_only_one_short_gap(
    gap: int, fixed: bool, extra: int
) -> None:
    """A permitted return joins 20 plus 11 days; a longer return does not."""
    rule = _CUMULATION.model_copy(
        update={"continuous_extension_days": 120, "continuous_extension_gap_months": 2}
    )
    prior = SicknessEpisode("prior", _FIRST, _FIRST + 19 * _D)
    start = prior.ended_on + (gap + 1) * _D
    current = SicknessEpisode("current", start, start + 10 * _D)
    treatment = CumulativeTreatment(
        _RULES, rule, current, (prior,), SicknessWorker(fixed_term=fixed)
    )
    assert continuous_extension(treatment, current.ended_on, 30) == extra


@pytest.mark.parametrize(
    ("nth", "beyond", "rate"),
    [
        (30, False, _ONE),
        (31, False, _HALF),
        (35, False, _HALF),
        (36, True, _ONE),
    ],
)
def test_the_extra_days_are_paid_at_the_reduced_rate(
    nth: int, beyond: bool, rate: Decimal
) -> None:
    """Thirty protected days, then five more at half pay, then no protection."""
    band = _CUMULATION.bands[0].model_copy(update={"full_pay_days": 40})
    rule = _CUMULATION.model_copy(
        update={"continuous_extension_days": 5, "bands": (band,)}
    )
    episode = SicknessEpisode("long", _FIRST, _FIRST + 39 * _D)
    treated = CumulativeTreatment(_RULES, rule, episode, ()).day(
        nth, _FIRST + (nth - 1) * _D
    )
    assert (treated.beyond_comporto, treated.rate) == (beyond, rate)


@pytest.mark.parametrize("reset", [None, 60])
def test_therapy_days_leave_only_the_protection_count(reset: int | None) -> None:
    """Of ten days three in hospital leave both counts, two of therapy only one."""
    rule = _CUMULATION.model_copy(
        update={
            "reset_after_days": reset,
            "excluded_from_counts": CountExclusions(
                therapy_days=True,
                therapy_comporto_only=True,
                certified_hospital=True,
                provenance=_PROVENANCE,
            ),
        }
    )
    episode = SicknessEpisode(
        "treated",
        _FIRST,
        _FIRST + 9 * _D,
        serious_illness=True,
        hospital_stays=((_FIRST, _FIRST + 2 * _D),),
        excluded_comporto_days=(_FIRST + 5 * _D, _FIRST + 6 * _D),
    )
    treatment = CumulativeTreatment(_RULES, rule, episode, ())
    assert treatment.chain_days(episode.ended_on) == 7
    assert treatment.window_days(episode.ended_on) == 5


@pytest.mark.parametrize(
    ("first", "last", "counted"),
    [
        (date(2026, 3, 1), date(2026, 3, 5), 5),
        (date(2026, 6, 28), date(2026, 7, 3), 3),
    ],
)
def test_the_pay_year_starts_on_its_month(
    first: date, last: date, counted: int
) -> None:
    """A pay year from July: March is in the year before, July opens the next."""
    band = _CUMULATION.bands[0].model_copy(update={"pay_year_start_month": 7})
    rule = _CUMULATION.model_copy(update={"bands": (band,)})
    treatment = CumulativeTreatment(
        _RULES, rule, SicknessEpisode("year", first, last), ()
    )
    assert treatment.chain_days(last) == counted


def test_onset_suspension_respects_therapy_endpoint_and_deduplicates() -> None:
    """Two contiguous stay certificates qualify and overlap counts only once."""
    rule = HospitalComportoRule(
        more_than_days=19,
        max_days=60,
        once_from_onset=True,
        therapy_from_onset_days=360,
    )
    model = _CUMULATION.model_copy(update={"hospital_comporto": rule})
    first = SicknessEpisode(
        "first", _FIRST, _FIRST + 9 * _D, hospital_stays=((_FIRST, _FIRST + 9 * _D),)
    )
    start = first.ended_on + _D
    last = _FIRST + 360 * _D
    second = SicknessEpisode(
        "second",
        start,
        last,
        hospital_stays=((start, start + 9 * _D),),
        excluded_comporto_days=(start, last - _D, last),
    )
    assert (
        hospital_left_out(
            model, [first, second], _FIRST, last, serious=False, days=_days
        )
        == 21
    )
    assert (
        hospital_left_out(
            model, [first], _FIRST, first.ended_on, serious=False, days=_days
        )
        == 0
    )


@pytest.mark.parametrize("certified", [True, False])
def test_only_certified_hospital_and_therapy_are_unlimited(certified: bool) -> None:
    """An ordinary stay uses the count, but an explicitly certified one does not."""
    last = _FIRST + 2 * _D
    episode = SicknessEpisode(
        "sick",
        _FIRST,
        last,
        serious_illness=certified,
        hospital_stays=((_FIRST, _FIRST),),
        excluded_comporto_days=(last,),
    )
    exclusions = CountExclusions(
        therapy_days=True,
        therapy_in_full=True,
        certified_hospital=True,
        provenance=_PROVENANCE,
    )
    assert therapy_in_full(exclusions, episode, _FIRST) is certified
    assert not therapy_in_full(exclusions, episode, _FIRST + _D)
    assert excluded_days(
        [episode], _FIRST, last, hospital=False, other=exclusions, for_pay=True
    ) == (2 if certified else 1)


def _allowance_terms() -> SicknessTerms:
    allowance = HospitalDailyAllowance(
        amount=Decimal("2.58"),
        role="eligible",
        stay_day=6,
        ordinary_day=31,
        continuation_share=Decimal("0.8"),
        provenance=_PROVENANCE,
    )
    ccnl = _RULES.model_copy(update={"hospital_daily_allowance": allowance})
    inps = InpsSickPayRates(
        carenza_days=0,
        annual_max_days=180,
        bands=[SickPayBand(day_from=1, day_to=180, rate=_HALF)],
        coverage=(SickPayCoverage(covered=True, source="test"),),
    )
    return SicknessTerms(
        rules=SickPayRules(inps, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        roles=frozenset({"eligible"}),
    )


def test_allowance_in_an_ordinary_long_sickness() -> None:
    """Only day 31 qualifies; the general allowance is not part of sick wages."""
    last = _FIRST + 30 * _D
    terms = _allowance_terms()
    illness = SicknessEpisode("ordinary", _FIRST, last)
    paid = SickDaySegment(last - _D, last, 30, SickDayKind.INDEMNIFIED, _ZERO, _ONE)
    unpaid = replace(paid, kind=SickDayKind.BEYOND_COMPORTO)
    pay = EpisodePay((paid,), (Decimal(2),))
    assert hospital_daily_allowance(illness, pay, terms) == Decimal("2.06")
    assert hospital_daily_allowance(illness, pay, replace(terms, quota=None)) == 0
    assert (
        hospital_daily_allowance(illness, pay, replace(terms, roles=frozenset())) == 0
    )
    assert (
        hospital_daily_allowance(illness, pay, replace(terms, paid_by_the_hour=True))
        == 0
    )
    assert (
        hospital_daily_allowance(illness, replace(pay, segments=(unpaid,)), terms) == 0
    )


def test_rolling_window_expires_old_economic_days() -> None:
    """The active pay chain is also bounded by its ordinary window."""
    prior = SicknessEpisode("prior", _FIRST, _FIRST + 3 * _D)
    current = SicknessEpisode("current", _FIRST + 10 * _D, _FIRST + 10 * _D)
    band = _CUMULATION.bands[0].model_copy(
        update={
            "annual_full_pay_days": 10,
            "window_days": 5,
        }
    )
    model = _CUMULATION.model_copy(update={"bands": (band,)})
    treatment = CumulativeTreatment(_RULES, model, current, (prior,))
    assert annual_restart_counts(treatment)[current.started_on] == 1
    assert annual_restart_counts(replace(treatment, cumulation=_CUMULATION)) == {}


def test_existing_uncapped_hospital_restart_uses_the_same_qualifying_date() -> None:
    """The legacy restart can be used without the annual cap."""
    end = _FIRST + 8 * _D
    episode = SicknessEpisode(
        "stay", _FIRST, end, hospital_stays=((_FIRST + 4 * _D, end),)
    )
    model = _CUMULATION.model_copy(
        update={"reset_after_days": 100, "hospital_restart_day": 3}
    )
    treatment = CumulativeTreatment(_RULES, model, episode, ())
    assert treatment.chain_days(_FIRST + 5 * _D) == 6
    assert treatment.chain_days(_FIRST + 6 * _D) == 1


def test_noncertified_stay_still_counts_when_exclusion_is_enabled() -> None:
    """Certification can be present as a typed fact, but no fact means no exclusion."""
    episode = SicknessEpisode(
        "stay", _FIRST, _FIRST, hospital_stays=((_FIRST, _FIRST),)
    )
    exclusions = CountExclusions(
        therapy_days=True,
        therapy_in_full=True,
        certified_hospital=True,
        provenance=_PROVENANCE,
    )
    assert (
        excluded_days([episode], _FIRST, _FIRST, hospital=False, other=exclusions) == 0
    )
    certified = replace(
        episode,
        serious_illness_kind=SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY,
    )
    assert therapy_in_full(exclusions, certified, _FIRST)
    ordinary = exclusions.model_copy(update={"certified_hospital": False})
    assert (
        excluded_days([certified], _FIRST, _FIRST, hospital=False, other=ordinary) == 0
    )


def test_onset_suspension_without_a_therapy_rule() -> None:
    """A stay-only suspension does not treat the therapy date as a stay."""
    last = _FIRST + 2 * _D
    episode = SicknessEpisode(
        "stay",
        _FIRST,
        last,
        hospital_stays=((_FIRST, _FIRST),),
        excluded_comporto_days=(last,),
    )
    rule = HospitalComportoRule(more_than_days=0, max_days=60, once_from_onset=True)
    model = _CUMULATION.model_copy(update={"hospital_comporto": rule})
    assert (
        hospital_left_out(model, [episode], _FIRST, last, serious=False, days=_days)
        == 1
    )
