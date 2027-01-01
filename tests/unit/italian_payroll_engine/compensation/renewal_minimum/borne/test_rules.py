"""The part of the renewal increment inside the pay the employer bears.

Agenzia delle Entrate circ. 2/E of 24 February 2026, par. 1: under the 5% go
"le assenze, per la sola parte integrata dal datore di lavoro".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from italian_payroll_engine.compensation.renewal_minimum.borne.rules import (
    borne_increment,
    top_up,
    topped_up_increment,
    with_taxed,
)
from italian_payroll_engine.compensation.renewal_minimum.rules import (
    RenewalMinimumAssessment,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
    BonusEarning,
    CompetencePeriod,
    MaternityItem,
    SicknessInpsItem,
    SicknessItem,
    WorkInjuryItem,
)

from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules

_D = Decimal
_LINE: dict[str, Any] = {
    "competence_period": CompetencePeriod(year=2026, month=7),
    "payment_date": date(2026, 7, 28),
    "quantity": _D(1),
}


def _absence(amount: str) -> AbsenceDeduction:
    return AbsenceDeduction(
        item_id="abs", amount=_D(amount), absence_days=_D(1), **_LINE
    )


def test_a_month_without_absences_keeps_the_whole_increment() -> None:
    """Nothing is lost; a bonus of the month does not count."""
    bonus = BonusEarning(item_id="b", amount=_D(500), **_LINE)
    assert borne_increment(_D(100), _D(1300), ()) == _D(100)
    assert borne_increment(_D(100), _D(1300), (bonus,)) == _D(100)


def test_unpaid_days_take_their_share() -> None:
    """Five days of 26 unpaid, 250 of 1,300: 100 x 1,050 / 1,300 = 80.77."""
    assert borne_increment(_D(100), _D(1300), (_absence("250"),)) == _D("80.77")
    halves = (_absence("125"), _absence("125"))
    assert borne_increment(_D(100), _D(1300), halves) == _D("80.77")


def test_the_top_up_gives_its_share_back_and_the_insurer_does_not() -> None:
    """650 deducted, 390 of the insurer and 260 of the employer.

    The employer bears 650 + 260 = 910 of 1,300: 70 of the 100.
    """
    line: dict[str, Any] = {"amount": _D(390), **_LINE}
    insurers = (
        SicknessInpsItem(item_id="i", sick_days=_D(13), **line),
        MaternityItem(item_id="i", absence_days=_D(13), **line),
        WorkInjuryItem(item_id="i", absence_days=_D(13), **line),
    )
    top_up: dict[str, Any] = {"amount": _D(260), **_LINE}
    employers = (
        SicknessItem(item_id="e", sick_days=_D(13), **top_up),
        AbsenceIntegrationItem(item_id="e", absence_days=_D(13), **top_up),
    )
    for insurer in insurers:
        for employer in employers:
            items = (_absence("650"), insurer, employer)
            assert borne_increment(_D(100), _D(1300), items) == _D("70.00")


def test_days_the_employer_pays_whole_keep_their_share() -> None:
    """Waiting days at 100%, or a top-up a cent above: the whole increment."""
    for paid in ("150", "150.01"):
        waiting = SicknessItem(item_id="e", sick_days=_D(3), amount=_D(paid), **_LINE)
        items = (_absence("150"), waiting)
        assert borne_increment(_D(100), _D(1300), items) == _D(100)


def test_a_month_all_unpaid_carries_no_increment() -> None:
    """A deduction of the whole pay, or above the pay the absences reduce."""
    assert borne_increment(_D(100), _D(1300), (_absence("1300"),)) == 0
    assert borne_increment(_D(100), _D(1300), (_absence("1400"),)) == 0


def test_the_top_up_of_who_is_paid_by_the_hour_comes_on_top() -> None:
    """90 in the hours worked; 260 of 1,300 topped up carry 20 of the 100.

    The day the run withholds from the hours, 100 of 900, takes a ninth.
    """
    employer = AbsenceIntegrationItem(
        item_id="e", absence_days=_D(5), amount=_D(260), **_LINE
    )
    insurer = WorkInjuryItem(item_id="i", absence_days=_D(5), amount=_D(390), **_LINE)
    items = (insurer, employer)
    month = (_D(100), _D(1300))
    assert top_up(items) == _D(260)
    assert topped_up_increment(_D(90), items, _D(900), *month) == _D(110)
    less = (*items, _absence("100"))
    assert topped_up_increment(_D(90), less, _D(900), *month) == _D(100)
    assert topped_up_increment(_D(0), less, _D(0), *month) == _D(20)


def test_tax_is_recomputed_without_changing_the_whole_increment() -> None:
    """The employer bears 70 of 100; tax is 70 x 5% = 3.50, not 5.00."""
    decision = CalculationDecision(
        capability="rinnovo_substitute_tax",
        status=CalculationStatus.FINAL,
        reason_code="renewal_increment_in_minimum_taxed",
        rule="rinnovo",
        rule_version="2026",
        inputs={"increment": _D(100), "eligible_amount": _D(100)},
        amount=_D(5),
    )
    whole = RenewalMinimumAssessment(
        decision=decision, issues=(), taxed_increment=_D(100)
    )

    reduced = with_taxed(whole, _D(70), load_variable_pay_rules(2026).rinnovo)

    assert reduced.taxed_increment == _D(70)
    assert reduced.decision.inputs == {"increment": _D(100), "eligible_amount": _D(70)}
    assert reduced.decision.amount == _D("3.50")
    assert whole.decision.amount == _D(5)
    assert whole.decision.inputs["eligible_amount"] == _D(100)
