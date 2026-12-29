"""A supplement whose base is that of the maggiorazione alone.

Pulizia artigianato art. 20: the hours of a holiday at the "retribuzione globale
oraria", the maggiorazione "calcolata sulla retribuzione tabellare".  Level 5 in
March 2026 with a superminimo of 100.00: (1,444.26 + 100) / 173 = 8.926358 and
1,304.97 / 173 = 7.543179.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


def test_the_hours_are_paid_whole_and_the_premium_on_its_base() -> None:
    """8 x 8.926358 = 71.41 and 8 x 7.543179 x 50% = 30.17."""
    result = commercio_run(
        HolidayWorkEvent(date(2026, 3, 12), hours=Decimal(8)),
        ccnl_id="pulizia-artigianato-confartigianato",
        level_code="5",
        individual_elements=(
            IndividualElement(
                "superminimo", Decimal(100), absorbable=False, as_of=date(2026, 1, 1)
            ),
        ),
    )

    posted = {
        e.amount for e in result.ledger_entries if "evt0" in e.entry_id and e.amount
    }
    assert {Decimal("71.41"), Decimal("30.17")} <= posted
    assert result.period_gross == Decimal("1544.26") + Decimal("101.58")


def test_a_base_of_the_whole_supplement_is_the_default() -> None:
    """Commercio names no such clause for any of its bands."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.time_supplements is not None

    bands = work.time_supplements.supplement_bands
    assert bands
    assert not any(band.base_of_premium for band in bands)
