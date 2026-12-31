"""Ristorazione collettiva: the end of the employment (CCNL 8 February 2018).

Level 4, EUR 1,652.69 to August 2026, 1,692.69 from September:

- art. 208 (PDF pp. 143-144): 20 days of notice up to five years, 30 up to
  ten, 45 beyond; art. 209 c. 1 pays "la normale retribuzione", with the ratei
  of the extra months, a day a thirtieth: 1,652.69 x 14 / 12 = 1,928.14 x 20 /
  30 = 1,285.43.  The increments, 33.05 each, are out of the 14th (art. 184):
  (1,652.69 x 14 + 33.05 x 13) / 12 = 1,963.94 for thirty days and, with four,
  (1,652.69 x 14 + 132.20 x 13) / 12 x 1.5 = 3,107.03;
- art. 199 c. 5 of the renewal of 5 June 2024 (p. 20): who resigns in the
  protected period has "una indennità pari a quella spettante in caso di
  preavviso" and owes none;
- art. 217 cc. 1-2 (p. 148): the TFR "in ogni caso di cessazione"; art. 110 c. 1
  (p. 93) also in the probation;
- art. 217 c. 3: "le frazioni di mese pari o superiori ai quindici giorni" are a
  whole month.  The month's quota is the pay due over 13.5 (art. 2120 c.c., the
  law c. 2 points to), so a part of a month accrues on its pay, also under
  fifteen days: declared reading, the more favourable to the worker;
- art. 85 c. 5 (p. 83): the extra months of a fixed term by the months worked;
- art. 147 c. 4 (p. 112): a damage is withheld "posteriormente
  all'accertamento", off the net.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, amount, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


def _ended(
    hired: date, last: date, cause: TerminationCause = TerminationCause.DISMISSAL
) -> EmploymentPeriod:
    just = None if cause is TerminationCause.MUTUAL_AGREEMENT else False
    return EmploymentPeriod(hired, last, cause, just_cause=just)


@pytest.mark.parametrize(
    ("level", "hired", "owed"),
    [
        ("4", date(2025, 1, 1), "1285.43"),
        ("4", date(2020, 1, 1), "1963.94"),
        ("4", date(2010, 1, 1), "3107.03"),
        ("6", date(2025, 1, 1), "850.68"),
    ],
    ids=["20-days", "30-days", "45-days", "level-six-15-days"],
)
def test_the_notice_indemnity_by_level_and_service(
    level: str, hired: date, owed: str
) -> None:
    """Arts. 208-209: the days of the band, the increments and the ratei in."""
    day = date(2026, 8, 31)
    result = run(
        8,
        ccnl=CATERING,
        hired=hired,
        period=_ended(hired, day),
        events=(NoticeIndemnityEvent(day),),
        employment={"level_code": level},
    )

    assert amount(result, "_evt0") == Decimal(owed)


def test_a_resignation_in_the_protected_period_is_paid_the_notice() -> None:
    """Art. 199 c. 5: twenty days of indemnity, no debt of the worker."""
    day = date(2026, 3, 10)
    leaving = EmploymentPeriod(
        date(2025, 1, 1),
        day,
        TerminationCause.RESIGNATION,
        naspi_case=NaspiCase.PROTECTED_MATERNITY,
    )
    result = run(3, ccnl=CATERING, period=leaving, events=(NoticeIndemnityEvent(day),))

    assert amount(result, "_evt0") == Decimal("1285.43")
    assert "notice_owed_by_worker" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    "cause",
    [
        TerminationCause.DISMISSAL,
        TerminationCause.RESIGNATION,
        TerminationCause.MUTUAL_AGREEMENT,
    ],
)
def test_the_tfr_is_due_whatever_the_cause(cause: TerminationCause) -> None:
    """Art. 217 c. 1, on a probation of twenty days.

    1,080.61 (17 / 26), the two ratei and 2.17 days of ferie, 137.72 each, and
    25.62 of permits: 1,519.39 / 13.5 less 0.5% of 1,519 = 104.95.
    """
    first = date(2026, 3, 1)
    result = run(
        3, ccnl=CATERING, hired=first, period=_ended(first, date(2026, 3, 20), cause)
    )

    (tfr,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))
    assert tfr.amount == Decimal("104.95")


def test_a_whole_month_and_a_part_accrue_the_tfr_on_their_pay() -> None:
    """1,652.69 / 13.5 less 8.27 = 114.15; ten days 635.65 / 13.5 less 3.18."""
    first = date(2026, 3, 1)
    whole = run(3, ccnl=CATERING)
    part = run(3, ccnl=CATERING, hired=first, period=_ended(first, date(2026, 3, 12)))

    accrued = [
        i.amount
        for r in (whole, part)
        for i in r.pay_items
        if i.item_id.startswith("tfr_")
    ]
    assert accrued == [Decimal("114.15"), Decimal("43.91")]


def test_a_fixed_term_has_the_extra_months_by_the_months_worked() -> None:
    """June to September: 4 / 12 of the 13th and, from July, 3 / 12 of the 14th."""
    first, term = date(2026, 6, 1), date(2026, 9, 30)
    result = run(
        9,
        ccnl=CATERING,
        hired=first,
        period=_ended(first, term, TerminationCause.MUTUAL_AGREEMENT),
        employment={
            "contract_type": FixedTerm(
                renewals=0,
                naspi_exclusion=NaspiExclusion.SEASONAL,
                term_ends_on=term,
            )
        },
    )

    paid = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
    assert paid == [Decimal("564.23"), Decimal("423.17")]


def test_a_proven_damage_is_withheld_from_the_net() -> None:
    """Art. 147 c. 4: 60.00 off the net, the gross alone."""
    damage = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(60),
        Decimal(60),
    )
    plain = run(3, ccnl=CATERING)
    held = run(3, ccnl=CATERING, employment={"personal_withholdings": (damage,)})

    assert held.period_gross == plain.period_gross
    assert plain.period_net - held.period_net == Decimal(60)
