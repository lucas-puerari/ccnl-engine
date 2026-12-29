"""Terme Federterme arts. 39, 50, 52 and 66: amounts the CCNL leaves to agreements.

CCNL of 8 October 2024: art. 39 VI (PDF p. 48), the premio di risultato of a
company agreement is "non [...] utili ai fini di alcun istituto legale e
contrattuale"; art. 52 (pp. 58-59), "una indennità mensile da concordarsi" for
the own vehicle; art. 50 (p. 58), "un adeguato indennizzo" where there is no
lodging and no transport.  The caller states each amount: a bonus of the
month, or an element he keeps out of the extra months and, since art. 43 II
(p. 51) does not list it, of the TFR: it pays the use of the worker's own car.

Art. 66 (p. 63): a loan is taken back "con ritenute per ogni periodo di paga
normalmente corrispondenti al 10% del prestito stesso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    IndividualElement,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from tests.knowledge.italian_payroll_engine.compensation.test_termali_monthly_pay_text import (  # noqa: E501
    monthly_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("aziende-termali-federterme")

_MARCH, _HIRED = PayrollRun.regular(2026, 3), date(2025, 1, 1)


def test_the_premio_di_risultato_is_out_of_every_institute() -> None:
    """500.00 more; the TFR falls by the 0.50% of L. 297/1982 on it, 2.50."""
    plain = monthly_run("3", _MARCH, _HIRED)
    bonus = BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    paid = monthly_run("3", _MARCH, _HIRED, bonus)

    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert tfr_quota(paid) - tfr_quota(plain) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months


@pytest.mark.parametrize("code", ["own_vehicle", "lodging"])
def test_an_agreed_indemnity_is_paid_with_the_month_alone(code: str) -> None:
    """120.00 a month more, nothing in the 14th; the TFR loses 0.60."""
    agreed = IndividualElement(
        code, Decimal(120), extra_months=False, tfr_relevant=False
    )
    plain = monthly_run("3", _MARCH, _HIRED)
    paid = monthly_run("3", _MARCH, _HIRED, elements=(agreed,))
    fourteenth = PayrollRun.fourteenth(2026, 6)

    assert paid.period_gross - plain.period_gross == Decimal(120)
    assert tfr_quota(paid) - tfr_quota(plain) == Decimal("-0.60")
    assert (
        monthly_run("3", fourteenth, _HIRED, elements=(agreed,)).period_gross
        == monthly_run("3", fourteenth, _HIRED).period_gross
    )


def test_a_loan_is_taken_back_by_a_tenth_a_month() -> None:
    """A loan of 1,000.00: 100.00 withheld, the pay of the month unchanged."""
    loan = PersonalWithholding(
        "loan",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(1000),
        Decimal(100),
    )
    result = monthly_run("5", _MARCH, _HIRED, withholdings=(loan,))
    withheld = [
        d.amount for d in result.decisions if d.inputs.get("withholding_id") == "loan"
    ]

    assert withheld == [Decimal(100)]
    assert result.period_gross == monthly_run("5", _MARCH, _HIRED).period_gross
