"""The sick days of a month count at most one monthly pay, rounded once.

A monthly pay of 2211.43 EUR divided by 26 days: 9 days are worth
2211.43 x 9 / 26 = 765.495, 765.50 rounded half up; 17 days 2211.43 x 17 /
26 = 1445.935, 1445.94.  Rounded apart they deduct 2211.44, one cent more
than the month; rounded once on the 26 days counted, the second band is
worth 2211.43 - 765.50 = 1445.93.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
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
from italian_payroll_engine.sickness.integration.hourly.rules import (
    HourlyEmployerIntegration,
    HourlyWaitingTier,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.handlers import EpisodePay, episode_pay
from italian_payroll_engine.sickness.pay.month.rules import month_quota, within_month
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_CHAIN = MonthlyPayChain(base=Decimal("2211.43"), seniority=Decimal(0), allowances=())
_DIVISOR = Decimal(26)


def _segment(first: int, last: int, kind: SickDayKind) -> SickDaySegment:
    return SickDaySegment(
        first=date(2026, 7, first),
        last=date(2026, 7, last),
        first_index=first,
        kind=kind,
        inps_rate=Decimal(0),
        worker_rate=Decimal(1),
    )


def test_bands_rounded_apart_exceed_the_month() -> None:
    """9 and 17 days of 26, each rounded half up, add up to 2211.44."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    seventeen = month_quota(_CHAIN, Decimal(17), _DIVISOR)
    assert (nine, seventeen) == (Decimal("765.50"), Decimal("1445.94"))
    assert nine + seventeen == Decimal("2211.44")


def test_bands_rounded_once_add_up_to_the_month() -> None:
    """The 17 days are the 26 counted less the 9 before: 1445.93."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    month = month_quota(_CHAIN, _DIVISOR, _DIVISOR)
    assert month == Decimal("2211.43")
    assert month - nine == Decimal("1445.93")


@pytest.mark.parametrize(
    ("units", "counted", "kept"),
    [
        # 13 days already counted by an earlier episode leave 13 of 26.
        ((3, 11), 13, (3, 10)),
        # Days past the comporto are deducted too: they spend the month.
        ((9, 17), 20, (6, 0)),
        ((5, 4, 18), 10, (5, 4, 7)),
    ],
)
def test_units_past_the_month_are_dropped(
    units: tuple[int, ...], counted: int, kept: tuple[int, ...]
) -> None:
    """The units of a month never pass its divisor, in day order."""
    assert within_month(
        tuple(map(Decimal, units)), Decimal(counted), _DIVISOR
    ) == tuple(map(Decimal, kept))


def test_the_quota_adds_the_seniority_to_the_base() -> None:
    """13 of 26 days of 2000.00 base and 100.00 seniority: 1000.00 + 50.00."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"), seniority=Decimal("100.00"), allowances=()
    )
    assert month_quota(chain, Decimal(13), _DIVISOR) == Decimal("1050.00")


def test_the_units_of_a_kind_sum_its_segments_only() -> None:
    """Carenza and the two indemnified segments are counted apart."""
    pay = EpisodePay(
        segments=(
            _segment(1, 3, SickDayKind.CARENZA),
            _segment(4, 20, SickDayKind.INDEMNIFIED),
            _segment(21, 25, SickDayKind.INDEMNIFIED),
        ),
        units=(Decimal(3), Decimal(14), Decimal(5)),
    )
    assert pay.units_of(SickDayKind.CARENZA) == Decimal(3)
    assert pay.units_of(SickDayKind.INDEMNIFIED) == Decimal(19)
    none = pay.units_of(SickDayKind.BEYOND_COMPORTO)
    assert (none, type(none)) == (Decimal(0), Decimal)


_MONDAY = date(2026, 3, 2)
_ONE_DAY = SicknessEpisode("one-day", _MONDAY, _MONDAY)
_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[
        SickPayBand(day_from=4, day_to=4, rate=Decimal("0.5")),
        SickPayBand(day_from=5, day_to=180, rate=Decimal("0.6")),
    ],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="synthetic test"),),
)
_WHOLE_PAY = SicknessRules(
    carenza_integration_rate=Decimal(1), full_pay_integration_rate=Decimal(1)
)


def _terms(ccnl: SicknessRules = _WHOLE_PAY) -> SicknessTerms:
    """Build the terms of a monthly worker.

    Returns:
        Terms with a wage of EUR 2600 and a divisor of 26 days.
    """
    return SicknessTerms(
        rules=SickPayRules(_INPS, True, ccnl),
        quota=DailyQuota(DailyDivisorMethod.BY_26, _DIVISOR),
        chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()),
    )


def _pay(terms: SicknessTerms, episode: SicknessEpisode = _ONE_DAY) -> EpisodePay:
    """Price the whole episode under the given terms.

    Returns:
        The episode's deduction and payments.
    """
    pay = episode_pay(episode, (episode.started_on, episode.ended_on), terms)
    assert pay is not None
    return pay


def _series(value: int) -> TimeSeries:
    """Build a constant schedule.

    Returns:
        A value in force throughout the year of the episode.
    """
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


@pytest.mark.parametrize(
    "terms",
    [
        pytest.param(replace(_terms(), rules=None), id="no-rule"),
        pytest.param(replace(_terms(), quota=None), id="no-quota"),
        pytest.param(replace(_terms(), chain=None), id="no-chain"),
    ],
)
def test_no_episode_pay_without_the_pricing_terms(terms: SicknessTerms) -> None:
    """Any one of the sickness rule, daily quota or pay chain is required."""
    assert episode_pay(_ONE_DAY, (_MONDAY, _MONDAY), terms) is None


@pytest.fixture
def hourly_terms() -> SicknessTerms:
    """Use a half-pay coefficient for hourly waiting pay.

    Returns:
        Terms with EUR 10 per hour and eight hours per day.
    """
    ccnl = _WHOLE_PAY.model_copy(
        update={
            "hourly_employer_integration": HourlyEmployerIntegration(
                weekly_days=5,
                standard_weekly_hours=Decimal(40),
                waiting_days=3,
                waiting_tiers=(
                    HourlyWaitingTier(more_than_days=0, coefficient=Decimal("0.5")),
                ),
            )
        }
    )
    chain = MonthlyPayChain(Decimal(1600), Decimal(0), ())
    return replace(
        _terms(ccnl),
        paid_by_the_hour=True,
        chain=chain,
        hourly_chain=chain,
        quota=DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(160), Decimal(8)),
    )


def test_hourly_sick_hours_do_not_deduct_pay(hourly_terms: SicknessTerms) -> None:
    """The eight unworked hours were never included in the hourly wage."""
    assert _pay(hourly_terms).absence == Decimal(0)


def test_hourly_waiting_pay_uses_the_direct_coefficient(
    hourly_terms: SicknessTerms,
) -> None:
    """The clause replaces the monthly target: 1600 / 160 x 8 x 50% = 40."""
    assert _pay(hourly_terms).carenza == Decimal(40)


def test_prior_net_wage_changes_waiting_pay_but_not_the_deduction() -> None:
    """EUR 1404 net / 90% / 26 = 60 paid; current 2600 / 26 = 100 deducted."""
    ccnl = _WHOLE_PAY.model_copy(
        update={
            "prior_net_pay_provenance": RuleProvenance(status=ProvenanceStatus.MISSING)
        }
    )
    terms = replace(_terms(ccnl), employee_rate=Decimal("0.10"))
    episode = replace(_ONE_DAY, prior_normal_net_monthly_pay=Decimal(1404))
    pay = _pay(terms, episode)
    assert (pay.carenza, pay.absence) == (Decimal(60), Decimal(100))


def test_waiting_pay_includes_the_prorated_agreed_share() -> None:
    """A qualifying day pays the EUR 100 quota and EUR 520 / 26 = 20 extra."""
    terms = replace(_terms(), agreed_share=Decimal(520))
    assert _pay(terms).carenza == Decimal(120)


def test_accessory_cut_reaches_the_waiting_pay() -> None:
    """One waiting day loses EUR 260 / 26 = 10 from its EUR 110 gross quota."""
    ccnl = _WHOLE_PAY.model_copy(update={"first_days_without_accessory_pay": 10})
    accessory = Allowance(
        code="ACCESSORY",
        description="Accessory pay",
        monthly=_series(260),
        accessory_pay=True,
    )
    chain = MonthlyPayChain(Decimal(2600), Decimal(0), ((accessory, Decimal(260)),))
    assert _pay(replace(_terms(ccnl), chain=chain)).carenza == Decimal(100)


def test_only_wholly_unpaid_days_add_to_unpaid_units() -> None:
    """Monday through Thursday: three unpaid waiting days, then an INPS day."""
    ccnl = _WHOLE_PAY.model_copy(update={"carenza_integration_rate": Decimal(0)})
    episode = SicknessEpisode("mixed-pay", _MONDAY, date(2026, 3, 5))
    assert _pay(_terms(ccnl), episode).unpaid == Decimal(3)


@pytest.fixture
def ratei_case() -> tuple[SicknessTerms, SicknessEpisode]:
    """Use a full prior month of EUR 3600 and a thirteenth month.

    Returns:
        Terms that withhold ratei and an episode with two indemnified bands.
    """
    ccnl = _WHOLE_PAY.model_copy(
        update={"counted_indemnity": CountedIndemnity.MONTHLY_PAY}
    )
    terms = replace(
        _terms(ccnl),
        category=WorkerCategory.IMPIEGATO,
        monthly_payments=_series(13),
        chain=MonthlyPayChain(Decimal(3600), Decimal(0), ()),
    )
    episode = SicknessEpisode(
        "ratei",
        _MONDAY,
        date(2026, 3, 6),
        inps_base=InpsSicknessBase(
            theoretical_pay=Decimal(3600), recurring_annual=Decimal(0)
        ),
    )
    return terms, episode


def test_episode_exposes_the_statutory_daily_base(
    ratei_case: tuple[SicknessTerms, SicknessEpisode],
) -> None:
    """INPS uses (3600 + 3600 / 12) / 30 = EUR 130, not 3600 / 26."""
    assert _pay(*ratei_case).inps_base == Decimal(130)


def test_ratei_add_up_across_indemnified_bands(
    ratei_case: tuple[SicknessTerms, SicknessEpisode],
) -> None:
    """Both bands are topped up: of the EUR 10 daily ratei, INPS pays 5 + 6."""
    assert _pay(*ratei_case).insurer_ratei == Decimal(11)


def test_a_reduced_target_exclusion_leaves_the_other_quotas_intact() -> None:
    """Only day five loses 10 of its 100 target before applying the 75% rate."""
    band = SicknessSeniorityBand(
        seniority_months_from=0, full_pay_days=4, comporto_days=20
    )
    ccnl = _WHOLE_PAY.model_copy(
        update={
            "cumulation": SicknessCumulation(
                window_years=1, bands=(band,), reduced_integration_rate=Decimal("0.75")
            )
        }
    )
    terms = replace(_terms(ccnl), reduced_monthly_exclusion=Decimal(260))
    pay = _pay(terms, SicknessEpisode("mixed", _MONDAY, date(2026, 3, 6)))

    assert (pay.absence, pay.inps, pay.carenza) == tuple(map(Decimal, (500, 110, 300)))
    assert pay.integration == Decimal("57.50")


def test_cumulation_report_stops_at_the_end_of_the_paid_span() -> None:
    """Two days posted for a four-day illness count as two in the report."""
    band = SicknessSeniorityBand(
        seniority_months_from=0, full_pay_days=10, comporto_days=20
    )
    ccnl = _WHOLE_PAY.model_copy(
        update={
            "cumulation": SicknessCumulation(
                window_years=1, bands=(band,), reduced_integration_rate=Decimal("0.5")
            )
        }
    )
    episode = SicknessEpisode("cumulated", _MONDAY, date(2026, 3, 5))
    pay = episode_pay(episode, (_MONDAY, date(2026, 3, 3)), _terms(ccnl))
    assert pay is not None
    assert pay.report is not None
    assert (pay.report.chain_days, pay.report.window_days) == (2, 2)
