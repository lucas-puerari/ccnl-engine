"""Direct employer integration of hourly building workers under Art. 26.

March 2026 level 1: minimum 1117.36 + ex contingenza 512.87 =
1630.23 per 173 hours, excluding EDR 10.33. Each payable day takes
40/6 hours; Sundays and holidays do not receive the employer coefficient.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.hourly.rules import (
    HourlyEmployerIntegration,
    hourly_employer_pay,
)
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.sickness.pay.hourly.rules import hourly_segment_pay
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms
from italian_payroll_engine.types import present


def _hourly_rule() -> HourlyEmployerIntegration:
    rules = load_ccnl("edilizia-ance").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    spec = rules.sickness_rules.hourly_employer_integration
    assert spec is not None
    return spec


def test_non_hourly_ance_keeps_monthly_target_and_absence() -> None:
    """At 1730/26, 3 waiting days deduct 199.62; legacy zero rate pays zero."""
    agreement = load_ccnl("edilizia-ance").work_rules
    assert agreement is not None
    assert agreement.sickness_rules is not None
    rules = SickPayRules(
        inps=InpsSickPayRates(
            carenza_days=3,
            bands=[SickPayBand(day_from=4, day_to=20, rate=Decimal("0.5"))],
            annual_max_days=180,
            coverage=(SickPayCoverage(covered=True, source="test: covered"),),
        ),
        inps_cover=True,
        ccnl=agreement.sickness_rules,
    )
    episode = SicknessEpisode("monthly", date(2026, 3, 2), date(2026, 3, 4))
    terms = SicknessTerms(
        rules=rules,
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        paid_by_the_hour=False,
        history=SicknessHistory(),
    )
    pay = episode_pay(episode, (episode.started_on, episode.ended_on), terms)
    assert pay is not None
    assert pay.absence == Decimal("199.62")
    assert pay.carenza == Decimal(0)


def test_inps_gates_and_episode_end() -> None:
    """A 0.3795 band pays 0 without INPS; day 181 pays 0 with INPS.

    Day 181 without INPS uses 0.5495; day 366 pays 0 after the last
    employer band. The coefficient is applied before hourly rounding.
    """
    spec = _hourly_rule()
    assert spec.coefficient(4, 30, Decimal(0)) == 0
    assert spec.coefficient(181, 181, Decimal("0.5")) == 0
    assert spec.coefficient(181, 181, Decimal(0)) == Decimal("0.5495")
    assert spec.coefficient(366, 366, Decimal(0)) == 0


@pytest.mark.parametrize(
    "kind", [SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT]
)
def test_unpaid_days_have_no_employer_hourly_payment(kind: SickDayKind) -> None:
    """A 10 EUR/hour base times 40/6 hours times 0 is EUR 0.00."""
    segment = SickDaySegment(
        first=date(2026, 3, 2),
        last=date(2026, 3, 2),
        first_index=1,
        kind=kind,
        inps_rate=Decimal(0),
        worker_rate=Decimal(0),
    )
    assert hourly_employer_pay(
        _hourly_rule(),
        segment,
        MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        Decimal(173),
        Decimal(40),
        frozenset(),
        30,
    ) == Decimal(0)


def test_a_missed_check_takes_the_share_of_each_day() -> None:
    """INPS days 4 to 6 at 0.3795 x 10 x 40/6 = 25.30: none, half and whole."""
    segment = SickDaySegment(
        first=date(2026, 3, 3),
        last=date(2026, 3, 5),
        first_index=4,
        kind=SickDayKind.INDEMNIFIED,
        inps_rate=Decimal("0.5"),
        worker_rate=Decimal("0.5"),
    )
    shares = {
        (4, date(2026, 3, 3)): Decimal(0),
        (5, date(2026, 3, 4)): Decimal("0.5"),
        (6, date(2026, 3, 5)): Decimal(1),
    }
    paid = hourly_employer_pay(
        _hourly_rule(),
        segment,
        MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        Decimal(173),
        Decimal(40),
        frozenset(),
        30,
        kept=lambda index, day: shares[index, day],
    )
    assert paid == Decimal("37.95")


def test_only_named_monthly_and_hourly_allowances_enter_the_base() -> None:
    """One day: ((1557 + 173) / 173 + 2) x 6 x 0.3795 = 27.324, paid as 27.32."""
    first = date(2026, 3, 5)

    def series(value: str) -> TimeSeries:
        return TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=first, valid_until=None, value=Decimal(value)
                ),
            )
        )

    contingenza = Allowance(
        code="CONTINGENZA", description="Ex contingenza", monthly=series("173")
    )
    edr = Allowance(code="EDR", description="EDR", monthly=series("519"))
    its = Allowance(
        code="its",
        description="Provincial allowance",
        monthly=series("0"),
        hourly=series("2"),
    )
    evr = Allowance(
        code="evr",
        description="Variable allowance",
        monthly=series("0"),
        hourly=series("5"),
    )
    chain = MonthlyPayChain(
        Decimal(1557),
        Decimal(0),
        (
            (contingenza, Decimal(173)),
            (edr, Decimal(519)),
            (its, Decimal(0)),
            (evr, Decimal(0)),
        ),
    )
    segment = SickDaySegment(
        first, first, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.5")
    )

    assert hourly_employer_pay(
        _hourly_rule(), segment, chain, Decimal(173), Decimal(36), frozenset(), 7
    ) == Decimal("27.32")


def test_sundays_and_holidays_are_unpaid_but_saturday_is_paid() -> None:
    """April 30, May 2 and May 4 each pay 10 x (40/6) x 0.3795 = 25.30."""
    segment = SickDaySegment(
        date(2026, 4, 30),
        date(2026, 5, 4),
        4,
        SickDayKind.INDEMNIFIED,
        Decimal("0.5"),
        Decimal("0.5"),
    )

    assert hourly_employer_pay(
        _hourly_rule(),
        segment,
        MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        Decimal(173),
        Decimal(40),
        frozenset({date(2026, 5, 1)}),
        8,
    ) == Decimal("75.90")


def test_absence_reduction_applies_to_the_hourly_payment_before_rounding() -> None:
    """Discontinuous worker: 25.30 x (1 - 52/208) = 18.975, paid as 18.98."""
    day = date(2026, 3, 5)
    segment = SickDaySegment(
        day, day, 4, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.5")
    )

    assert hourly_employer_pay(
        _hourly_rule(),
        segment,
        MonthlyPayChain(Decimal(2080), Decimal(0), ()),
        Decimal(208),
        Decimal(40),
        frozenset(),
        7,
        absence_hours=Decimal(52),
    ) == Decimal("18.98")


@pytest.mark.parametrize("hourly", [True, False])
def test_hourly_exclusion_leaves_inps_advance_unchanged(hourly: bool) -> None:
    """EUR 5.00 advanced by INPS stays EUR 5.00; excluded employer pays zero."""
    day = date(2026, 3, 2)
    segment = SickDaySegment(
        first=day,
        last=day,
        first_index=4,
        kind=SickDayKind.INDEMNIFIED,
        inps_rate=Decimal("0.5"),
        worker_rate=Decimal("0.5"),
    )
    paid = (Decimal(5), Decimal(0), Decimal(0))
    assert (
        hourly_segment_pay(
            paid,
            _hourly_rule(),
            segment,
            SicknessEpisode("ill", day, day),
            SicknessTerms(paid_by_the_hour=hourly),
            MonthlyPayChain(Decimal(1730), Decimal(0), ()),
            Decimal(173),
            excluded=hourly,
        )
        == paid
    )


def test_hourly_replacement_respects_the_missed_check_share() -> None:
    """Days 4 to 6 pay zero, half and half: one day at €25.30, INPS unchanged."""
    first, last = date(2026, 3, 5), date(2026, 3, 7)
    segment = SickDaySegment(
        first, last, 4, SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(".5")
    )
    episode = SicknessEpisode(
        "sample", date(2026, 3, 2), date(2026, 3, 11), missed_check_on=first
    )
    ordinary = present(present(load_ccnl("edilizia-ance").work_rules).sickness_rules)
    ccnl = ordinary.model_copy(
        update={
            "owed": OwedSickPay(missed_check_days=4, missed_check_share=Decimal(".5")),
            "after_probation": False,
        }
    )
    terms = SicknessTerms(
        rules=SickPayRules(load_sick_pay_rates(), True, ccnl), paid_by_the_hour=True
    )
    actual = hourly_segment_pay(
        (Decimal(50), Decimal(20), Decimal(0)),
        _hourly_rule(),
        segment,
        episode,
        terms,
        MonthlyPayChain(Decimal(1730), Decimal(0), ()),
        Decimal(173),
        excluded=False,
    )
    assert actual == (Decimal(50), Decimal("25.30"), Decimal(0))


@pytest.mark.parametrize(
    ("reduces", "divisor", "hours", "share"),
    [
        (False, Decimal(173), Decimal(8), Decimal(1)),
        (True, Decimal(173), None, Decimal(1)),
        (True, Decimal(173), Decimal(0), Decimal(1)),
        (True, Decimal(208), Decimal(52), Decimal("0.75")),
        (True, Decimal(173), Decimal(173), Decimal(0)),
        (True, Decimal(173), Decimal(500), Decimal(0)),
    ],
)
def test_the_reduction_share_of_the_treatment(
    *, reduces: bool, divisor: Decimal, hours: Decimal | None, share: Decimal
) -> None:
    """One less the hours over the worker's divisor, never below zero."""
    spec = _hourly_rule().model_copy(update={"absence_reduction": reduces})
    assert spec.reduction(hours, divisor) == share


def test_the_ance_operai_have_the_reduction() -> None:
    """The bundle states the reduction of Art. 26 for the operai."""
    assert _hourly_rule().absence_reduction
