"""Direct checks for sickness comparators and certified inpatient dates."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.models import AbsenceRules
from italian_payroll_engine.absence.named.vacation.rules import (
    without_hospital_vacation,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.calendar_pay.models import (
    CalendarFullPay,
)
from italian_payroll_engine.sickness.cumulation.calendar_pay.rules import (
    calendar_pay_rate,
)
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.hospital.inpatient.models import InpatientTreatment
from italian_payroll_engine.sickness.hospital.inpatient.rules import inpatient_day
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.agreed.rules import (
    normal_waiting_pay,
    waiting_global_issues,
)
from italian_payroll_engine.sickness.pay.reference.historical.rules import (
    comparator_amount,
    historical_gross,
    historical_pay_issues,
)
from italian_payroll_engine.sickness.pay.segment.rules import _inpatient_basis

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_DAY = date(2026, 3, 5)
_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_ZERO = Decimal(0)
_ONE = Decimal(1)
_HALF = Decimal("0.50")
_BAND = SicknessDayBand(day_from=4, day_until=21, integration_rate=Decimal("0.75"))


def _rules(**data: object) -> SickPayRules:
    """Build the contract terms used by the pure day and amount helpers.

    Returns:
        The rules with only the fields read by these helpers.
    """
    return cast(
        "SickPayRules",
        SimpleNamespace(
            ccnl=SicknessRules.model_validate({
                "carenza_integration_rate": _ONE,
                "full_pay_integration_rate": _ONE,
                **data,
            }),
            holidays=frozenset(),
        ),
    )


def _event(days: int, recognition: bool | None) -> SicknessEpisode:
    """Build a sickness with a stated number of days.

    Returns:
        A sickness ending on the common test date.
    """
    return SicknessEpisode(
        "episode", _DAY - timedelta(days=days - 1), _DAY, inps_recognized=recognition
    )


@pytest.mark.parametrize(
    ("enabled", "recognition", "days", "ordinary", "expected"),
    [
        (False, True, 2, _HALF, _HALF),
        (True, None, 2, _HALF, _HALF),
        (True, False, 2, _HALF, _HALF),
        (True, True, 2, _ONE, _ONE),
        (True, True, 2, _HALF, _ONE),
        (True, True, 3, _HALF, _HALF),
    ],
)
def test_annual_guarantee(
    enabled: bool,
    recognition: bool | None,
    days: int,
    ordinary: Decimal,
    expected: Decimal,
) -> None:
    """Do not replace an ordinary target unless the recognised annual band wins."""
    limit = CalendarFullPay(days=2, provenance=_SOURCE) if enabled else None
    outside = SicknessEpisode(
        "lastyear", date(2025, 1, 1), date(2025, 1, 2), inps_recognized=True
    )
    denied = SicknessEpisode(
        "denied", date(2026, 1, 1), date(2026, 1, 2), inps_recognized=False
    )
    assert (
        calendar_pay_rate(
            limit, _event(days, recognition), (outside, denied), _DAY, ordinary
        )
        == expected
    )


@pytest.mark.parametrize(
    ("clause", "admitted", "index", "holiday", "expected"),
    [
        (False, True, 4, False, _ONE),
        (True, False, 4, False, _ONE),
        (True, True, 4, False, Decimal("0.75")),
        (True, True, 21, False, _ONE),
        (True, True, 4, True, _ONE),
    ],
)
def test_inpatient_band(
    clause: bool, admitted: bool, index: int, holiday: bool, expected: Decimal
) -> None:
    """Use inpatient net pricing only on admitted dates; keep the holiday target."""
    hospital = (
        InpatientTreatment(bands=(_BAND,), follows_indemnity=True, provenance=_SOURCE)
        if clause
        else None
    )
    rules = SickPayRules(
        inps=load_sick_pay_rates(),
        inps_cover=True,
        ccnl=_rules(inpatient_treatment=hospital).ccnl,
        holidays=frozenset({_DAY}) if holiday else frozenset(),
    )
    selected, target, net = inpatient_day(
        rules, CcnlDay(False, _ONE, _ONE), index, _DAY, admitted=admitted
    )
    assert target.rate == expected
    assert selected.ccnl.integration_follows_indemnity is net is (clause and admitted)
    segment = SickDaySegment(
        _DAY, _DAY, index, SickDayKind.INDEMNIFIED, _HALF, expected, inpatient_net=net
    )
    terms = cast("SicknessTerms", SimpleNamespace())
    assert _inpatient_basis((selected, terms), segment)[0].ccnl.net_basis is net


@pytest.mark.parametrize(
    ("rule", "amount", "noticed"),
    [
        (None, None, False),
        (False, None, False),
        (True, None, True),
        (True, Decimal(900), False),
    ],
)
def test_historical_net_comparator(
    rule: bool | None, amount: Decimal | None, noticed: bool
) -> None:
    """Gross up a stated prior comparator without repricing a current-pay clause."""
    args = {"prior_net_pay_provenance": _SOURCE} if rule else {}
    terms = cast(
        "SicknessTerms",
        SimpleNamespace(
            rules=None if rule is None else _rules(**args),
            employee_rate=Decimal("0.10"),
        ),
    )
    event = SicknessEpisode("s", _DAY, _DAY, prior_normal_net_monthly_pay=amount)
    monthly = historical_gross(event, terms)
    assert comparator_amount(Decimal(120), monthly, Decimal("0.1")) == (
        100 if amount else 120
    )
    assert bool(historical_pay_issues(event, terms)) is noticed


@pytest.mark.parametrize(
    ("limit", "days", "paid", "seen"),
    [
        (None, 6, True, False),
        (5, 5, True, False),
        (5, 6, True, True),
        (5, 6, False, False),
    ],
)
def test_global_waiting_notice(
    limit: int | None, days: int, paid: bool, seen: bool
) -> None:
    """Only a paid long spell may lack elements of the global waiting basis."""
    rules = _rules(normal_waiting_until_days=limit)
    segment = SickDaySegment(_DAY, _DAY, 1, SickDayKind.CARENZA, _ZERO, _ONE)
    terms = cast(
        "SicknessTerms",
        SimpleNamespace(rules=rules, history=SimpleNamespace(offset=lambda _: 0)),
    )
    pay = cast("EpisodePay", SimpleNamespace(carenza=int(paid), segments=(segment,)))
    event = _event(days, None)
    assert normal_waiting_pay(segment, event, rules, terms) is (
        limit is not None and days <= limit
    )
    assert bool(waiting_global_issues(event, terms, pay)) is seen


def test_exact_ferie_dates_are_removed_only_during_a_stay() -> None:
    """Leave any aggregate or non-ferie event unchanged."""
    prior = _DAY - timedelta(days=1)
    sickness = SicknessEpisode("stay", _DAY, _DAY, hospital_stays=((_DAY, _DAY),))
    kept = (
        sickness,
        LeaveTakenEvent(prior, LeaveBucket.FERIE, _ONE),
        LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(2)),
        LeaveTakenEvent(_DAY, LeaveBucket.ROL, _ONE),
    )
    events = (*kept, LeaveTakenEvent(_DAY, LeaveBucket.FERIE, _ONE))
    assert without_hospital_vacation(events, None) == events
    assert without_hospital_vacation(events, AbsenceRules()) == events
    assert (
        without_hospital_vacation(
            events, AbsenceRules(hospital_suspends_vacation=_SOURCE)
        )
        == kept
    )
