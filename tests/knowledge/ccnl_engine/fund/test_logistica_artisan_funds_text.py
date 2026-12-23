"""Logistica, Sezione quarta - Artigiana, arts. 1-2: EBNA and SAN.ARTI.

Testo unico of 25 September 2025 (PDF 99d743d09249), pp. 103-107:

- the interconfederal agreement of 17 December 2021, "parte integrante" of
  the section: "euro 11,65 mensili per dodici mensilità (dovuta per intero
  anche per i lavoratori con contratto part-time e con contratto di
  apprendistato)"; a firm outside the bilateralità owes "€ 30 lordi mensili
  per 13 mensilità", outside the TFR and in proportion to the hours of a
  part-timer (art. 1 point 4);
- art. 2: SAN.ARTI. for the permanent workers, the apprentices and the fixed
  terms "di durata almeno pari a 12 mesi", "€ 10.42 mensili per 12
  mensilità"; not enrolled, "25€ lordi mensili per 14 mensilità".

The CCNL pays 14 months, so the 13 payments of 30.00, EUR 390 a year, are
32.50 with each monthly pay.  The 10% INPS solidarity on 10.42 is 1.04.  A
part-timer at 20 of 39 hours takes 30 x 20/39 = 15.38 on 13 payments, 16.66 a
month, and 25 x 20/39 = 12.82.  The TFR of a month moves by the 0.50% of the
INPS base alone: 57.50 more of gross, 0.29 or 0.28 less.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.employment.fact.inputs import WeeklyHours
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_LOGISTICA = "logistica-trasporto-confetra"

_HIRED = date(2026, 1, 1)
_PAID = frozenset({"ebna", "sanarti"})
_NONE: frozenset[str] = frozenset()
_JUNE = (PayrollRun.regular(2026, 6), date(2026, 6, 26))


def _items(
    funds: frozenset[str] | None,
    *,
    subsector: str | None = "artigianato",
    run: tuple[PayrollRun, date] = _JUNE,
    ended: date | None = None,
    weekly_hours: int | None = None,
) -> dict[str, Decimal]:
    hours = None if weekly_hours is None else WeeklyHours(Decimal(weekly_hours))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run[0],
            payment_date=run[1],
            employment=Employment(
                ccnl_id=_LOGISTICA,
                level_code="3",
                contract_type=Permanent() if ended is None else FixedTerm(),
                employment_period=EmploymentPeriod(_HIRED, ended),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=hours,
                full_time_weekly_hours=None
                if hours is None
                else WeeklyHours(Decimal(39)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(8), subsector=subsector, contractual_funds=funds
            ),
        )
    )
    return {
        i.item_id.replace(f"_{run[0].run_id}", ""): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("ebna", "sanarti", "ebilog", "sanilog", "tfr"))
    }


def _shares(items: dict[str, Decimal]) -> dict[str, Decimal]:
    return {k: v for k, v in items.items() if not k.startswith("tfr")}


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_fixed_term_of_the_whole_year_is_in_sanarti() -> None:
    """1 January to 31 December is 'almeno pari a 12 mesi': 10.42, else 25.00."""
    enrolled = _shares(_items(_PAID, ended=date(2026, 12, 31)))
    not_enrolled = _shares(_items(frozenset({"ebna"}), ended=date(2026, 12, 31)))

    assert enrolled["sanarti_er"] == Decimal("10.42")
    assert enrolled["sanarti_solidarity"] == Decimal("1.04")
    assert not_enrolled["sanarti_element"] == Decimal("25.00")
    assert "sanarti_er" not in not_enrolled


def test_the_firm_pays_ebna_and_sanarti_in_place_of_the_general_funds() -> None:
    """11.65 to EBNA, 10.42 to SAN.ARTI. with 1.04 to INPS, no Sanilog or Ebilog."""
    assert _shares(_items(_PAID)) == {
        "ebna_er": Decimal("11.65"),
        "sanarti_er": Decimal("10.42"),
        "sanarti_solidarity": Decimal("1.04"),
    }


def test_ebna_is_whole_for_a_part_timer() -> None:
    """'dovuta per intero anche per i lavoratori con contratto part-time'."""
    assert _items(_PAID, weekly_hours=20)["ebna_er"] == Decimal("11.65")


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_firm_outside_the_bilateral_system_owes_thirteen_payments() -> None:
    """30.00 on 13 payments: 32.50 a month, nothing on the extra months."""
    monthly = _shares(_items(frozenset({"sanarti"})))
    thirteenth = _items(
        frozenset({"sanarti"}),
        run=(PayrollRun.thirteenth(2026, 12), date(2026, 12, 16)),
    )

    assert monthly["ebna_element"] == Decimal("32.50")
    assert "ebna_er" not in monthly
    assert "ebna_element" not in thirteenth


def test_a_firm_that_does_not_enrol_in_sanarti_owes_fourteen_payments() -> None:
    """25.00 a month and on the tredicesima, no share to the fund."""
    monthly = _shares(_items(frozenset({"ebna"})))
    thirteenth = _items(
        frozenset({"ebna"}), run=(PayrollRun.thirteenth(2026, 12), date(2026, 12, 16))
    )

    assert monthly["sanarti_element"] == Decimal("25.00")
    assert "sanarti_er" not in monthly
    assert thirteenth["sanarti_element"] == Decimal("25.00")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_elements_of_a_part_timer_follow_the_hours() -> None:
    """20 of 39 hours: 16.66 and 12.82."""
    items = _items(_NONE, weekly_hours=20)

    assert items["ebna_element"] == Decimal("16.66")
    assert items["sanarti_element"] == Decimal("12.82")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_elements_stay_out_of_the_tfr() -> None:
    """57.50 / 13.5 = 4.26 would accrue: the quota moves by the 0.50% only."""
    moved = _items(_NONE)["tfr"] - _items(_PAID)["tfr"]

    assert moved in {Decimal("-0.28"), Decimal("-0.29")}


@pytest.mark.parametrize(
    ("ended", "enrolled"),
    [
        (date(2027, 3, 31), True),
        (date(2026, 12, 31), True),
        (date(2026, 12, 30), False),
        (date(2026, 6, 30), False),
    ],
    ids=["fifteen-months", "exact-year", "a-day-short", "six-months"],
)
def test_sanarti_covers_the_fixed_terms_of_twelve_months(
    ended: date, enrolled: bool
) -> None:
    """Art. 2: 'di durata almeno pari a 12 mesi'; EBNA covers every worker."""
    items = _items(_PAID, ended=ended)

    assert ("sanarti_er" in items) is enrolled
    assert items["ebna_er"] == Decimal("11.65")


def test_the_other_firms_keep_sanilog_and_ebilog() -> None:
    """No sub-sector stated: the main sector, 12.50 to Sanilog, 3.50 to Ebilog."""
    items = _items(frozenset({"ebilog"}), subsector=None)

    assert items["sanilog_er"] == Decimal("12.50")
    assert items["ebilog_er"] == Decimal("3.50")
    assert not [k for k in items if k.startswith(("ebna", "sanarti"))]


def test_an_unknown_sub_sector_is_refused() -> None:
    """The CCNL names one sub-sector: another code raises."""
    with pytest.raises(InvalidInputError, match=r"expected one of \['artigianato'\]"):
        _items(_PAID, subsector="cooperazione")
