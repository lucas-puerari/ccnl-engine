"""Chimica affini PMI, Fondapi from 2026 (ipotesi of 23 February 2026, p. 6).

"A far data dal 1° gennaio 2026, la contribuzione a carico azienda è incrementata
dello 0,10".  The Scheda of Fondapi of 29 July 2026 prints the rates with it: the
firm 1.66%, 2.00% to who pays 1.60% or more, the worker 1.06% at least, on the pay
of the TFR.  Its solidarity contribution is a tenth of its part.

Level D, 2,267.00: 37.63, 24.03 and 3.76; at 1.59% 36.05 of the worker, at 1.60%
45.34, 36.27 and 4.53.  Level H, 3,168.51: the 160.00 of the function are out of
the TFR (art. 63), so 52.60, 33.59 and 5.26.

The TFR (text of 2009, p. 281): "il 33% per i lavoratori con contribuzione
previdenziale antecedente il 28.04.1993", "il 100%" for the others; the sheets of the
fund say the same.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("level", "rate", "amounts"),
    [
        ("D", "0.0106", ("37.63", "24.03", "3.76")),
        ("D", "0.0159", ("37.63", "36.05", "3.76")),
        ("D", "0.0160", ("45.34", "36.27", "4.53")),
        ("H", "0.0106", ("52.60", "33.59", "5.26")),
    ],
    ids=["least", "under-the-step", "at-the-step", "quadro"],
)
def test_the_rates_with_the_increase(
    level: str, rate: str, amounts: tuple[str, str, str]
) -> None:
    """The firm, the worker and the solidarity of a month of 2026."""
    september = member_run(
        "chimica-affini-pmi-unionchimica",
        level,
        ("FONDAPI", rate),
        9,
        date(2026, 2, 1),
    )

    assert posted(september) == shares(*amounts)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("share", "paid"), [("1", "156.53"), ("0.33", "51.65")], ids=["whole", "third"]
)
def test_the_tfr_paid_to_the_fund(share: str, paid: str) -> None:
    """2,267.00 / 13.5 = 167.93 less 0.5% of 2,280.00, 11.40; 33% of the 156.53."""
    fund = PensionFundEnrolment(
        "FONDAPI",
        Decimal("0.0106"),
        tfr_to_fund=True,
        enrolled_on=date(2026, 2, 1),
        tfr_share=Decimal(share),
    )
    month = run(
        9,
        ccnl="chimica-affini-pmi-unionchimica",
        level="D",
        hired=date(2026, 1, 1),
        roles=frozenset(),
        fund=fund,
    )

    assert Decimal(paid) in [i.amount for i in month.pay_items]
