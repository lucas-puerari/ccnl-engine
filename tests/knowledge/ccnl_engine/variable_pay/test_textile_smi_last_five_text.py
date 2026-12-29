"""Five employer-stated settlements from signed 2022 arts. 91, 99, 102, 108, 112.

The employer verifies eligibility, actual days, cohort and INPS payments; the
one-off event states the resulting gross pay. No bonus is inferred from age,
category or the mere occurrence of a holiday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import BonusEvent
from tests.knowledge.ccnl_engine.support import regular_period
from tests.knowledge.ccnl_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")


def _run(amount: str | None = None, *, tfr: bool = True) -> PeriodResult:
    events = (
        (BonusEvent(date(2026, 4, 25), Decimal(amount), tfr_relevant=tfr),)
        if amount is not None
        else ()
    )
    return regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=4, events=events
    )


def test_impiegato_extra_ferie_paid_after_employer_approves_cash() -> None:
    """2022 art. 108 p. 107: one eligible extra day, 1853.17 / 173 * 8 = 85.70.

    This is beyond four weeks and not taken for production reasons; ordinary
    four-week leave cannot be bought out during service. Art. 78 has no closed
    exclusion of this remuneration from the severance base.
    """
    assert _run("85.70").period_gross - _run().period_gross == Decimal("85.70")
    assert tfr_quota(_run("85.70")) > tfr_quota(_run())


def test_intermedio_extra_ferie_paid_after_employer_approves_cash() -> None:
    """2022 art. 99 p. 102: one extra day is 8 * 1853.17 / 173 = EUR 85.70.

    The employer establishes a production need and chooses cash rather than a
    paid permit; it reports the day in the month it is liquidated.
    """
    assert _run("85.70").period_gross - _run().period_gross == Decimal("85.70")


def test_impiegata_1995_cohort_sixth_month_payment() -> None:
    """2022 art. 112 note 2 p. 109: 27% * EUR 1853.17 = EUR 500.36.

    The employer confirms employment already in force on 1 July 1995, the
    sixth month of absence and whether sickness pay is more favourable. The
    stated one-off is ordinary taxable and contributable earnings and enters
    severance pay under art. 78. Renewal p. 34 omits, but does not repeal, note 2.
    """
    paid, ordinary = _run("500.36"), _run()
    assert paid.period_gross - ordinary.period_gross == Decimal("500.36")
    assert paid.period_net - ordinary.period_net < Decimal("500.36")
    assert (
        paid.contribution_breakdown.employee > ordinary.contribution_breakdown.employee
    )
    assert paid.tax_computation.ordinary_tax > ordinary.tax_computation.ordinary_tax
    assert tfr_quota(paid) > tfr_quota(ordinary)


def test_intermedia_1995_cohort_sixth_month_payment() -> None:
    """2022 art. 102 note 2 pp. 103-104: 1853.17 * .27 = EUR 500.36.

    The employer attests the 1995 cohort and that sickness treatment, if any,
    does not exceed this amount. Renewal p. 34 does not explicitly abolish it.
    """
    assert _run("500.36").period_gross - _run().period_gross == Decimal("500.36")


def test_cig_holiday_employer_stated_inps_difference() -> None:
    """2022 art. 91 p. 95: 25 April after week two remains topped up.

    Illustrative net normal holiday EUR 71.28; INPS pays EUR 20 net:
    EUR 51.28 net difference. The employer states the separately calculated
    gross equivalent as a one-off; this example states EUR 51.28 gross.
    Other holidays after week two get no top-up. A gross one-off must not be
    confused with a computed net-to-gross conversion.
    """
    assert _run("51.28").period_gross - _run().period_gross == Decimal("51.28")
