"""The pay and the notice of an injury INAIL refuses."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.injury.refusal.rules import (
    injury_cover,
    refusal_issues,
    refused_pay,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_DAY = date(2026, 3, 10)
_PAY = InsuredPay(
    units=Decimal(10),
    deduction=Decimal(700),
    indemnity=Decimal(400),
    days=7,
    integration=Decimal(90),
    carenza=Decimal(210),
    carenza_units=Decimal(3),
    topped_up=frozenset({_DAY}),
    advanced_part=Decimal(300),
)


def _event(*, recognized: bool | None) -> WorkInjuryEvent:
    return WorkInjuryEvent(date(2026, 3, 6), _DAY, inail_recognized=recognized)


def _rules(*, follows: bool) -> InjuryRules:
    return InjuryRules(
        carenza_rate=Decimal(1),
        integration_rate=Decimal(1),
        integration_follows_indemnity=follows,
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )


@pytest.mark.parametrize("recognized", [None, True])
def test_an_injury_not_refused_keeps_its_pay(recognized: bool | None) -> None:
    """Unstated is as recognised, and neither has a notice."""
    event = _event(recognized=recognized)

    assert refused_pay(_PAY, _rules(follows=True), event) is _PAY
    assert refusal_issues(event) == ()


@pytest.mark.parametrize("rules", [None, _rules(follows=False)])
def test_the_employer_keeps_its_own_part(rules: InjuryRules | None) -> None:
    """Only what INAIL pays goes, and the part of it the employer advances."""
    assert refused_pay(_PAY, rules, _event(recognized=False)) == InsuredPay(
        units=Decimal(10),
        deduction=Decimal(700),
        indemnity=Decimal(0),
        days=7,
        integration=Decimal(90),
        carenza=Decimal(210),
        carenza_units=Decimal(3),
        topped_up=frozenset({_DAY}),
    )


def test_a_top_up_tied_to_the_indemnity_falls_with_it() -> None:
    """The waiting days stay."""
    pay = refused_pay(_PAY, _rules(follows=True), _event(recognized=False))

    assert pay == InsuredPay(
        units=Decimal(10),
        deduction=Decimal(700),
        indemnity=Decimal(0),
        days=7,
        carenza=Decimal(210),
        carenza_units=Decimal(3),
    )


@pytest.mark.parametrize(
    ("days", "topped_up", "integration", "cover"),
    [
        (7, 0, "0", DayCover.NOBODY),
        (2, 1, "90", DayCover.NOBODY),
        (1, 1, "0", DayCover.NOBODY),
        (1, 1, "90", DayCover.EMPLOYER),
        (0, 0, "0", DayCover.EMPLOYER),
    ],
    ids=["no-top-up", "one-day-without", "empty-top-up", "all-paid", "waiting-alone"],
)
def test_the_refused_days_without_pay_are_paid_by_nobody(
    days: int, topped_up: int, integration: str, cover: DayCover
) -> None:
    """The waiting days alone do not make the others paid."""
    pay = replace(
        _PAY,
        indemnity=Decimal(0),
        days=days,
        topped_up=frozenset({_DAY}) if topped_up else frozenset(),
        integration=Decimal(integration),
    )

    assert injury_cover(pay, _event(recognized=False)) is cover


@pytest.mark.parametrize("recognized", [None, True])
def test_an_injury_not_refused_keeps_its_payer(recognized: bool | None) -> None:
    """INAIL with an indemnity, the employer without one."""
    event = _event(recognized=recognized)
    unpaid = replace(_PAY, indemnity=Decimal(0), topped_up=frozenset())

    assert injury_cover(_PAY, event) is DayCover.INSURER
    assert injury_cover(unpaid, event) is DayCover.EMPLOYER


def test_the_refusal_is_noticed() -> None:
    """INPS may take the absence as an illness, which is another event."""
    (issue,) = refusal_issues(_event(recognized=False))

    assert issue.code == "injury_refused_by_inail"
    assert issue.capability == "workplace_injury"
    assert issue.fact == "inail_recognized"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "INAIL refuses the injury: no indemnity is counted. If INPS takes the "
        "absence as an illness, state it as a SicknessEpisode in place of the "
        "WorkInjuryEvent"
    )
