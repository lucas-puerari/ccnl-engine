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

The 13 payments of 30.00 are the twelve months and the 13th, none in the 14th.
The 10% INPS solidarity on 10.42 is 1.04.  A part-timer at 20 of 39 hours takes
30 x 20/39 = 15.38 and 25 x 20/39 = 12.82.  The TFR of a month moves by the
0.50% of the INPS base alone: 55.00 more of gross, 0.27 or 0.28 less.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_LOGISTICA = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_LEVEL = {_LOGISTICA: "3", _TRAVEL: "C3"}
_TRAINED = {_LOGISTICA: "4", _TRAVEL: "G1"}
_BOTH = pytest.mark.parametrize("ccnl", [_LOGISTICA, _TRAVEL], ids=["staff", "drivers"])

_HIRED = date(2026, 1, 1)
_PAID = frozenset({"ebna", "sanarti"})
_NONE: frozenset[str] = frozenset()
_JUNE = (PayrollRun.regular(2026, 6), date(2026, 6, 26))


def _items(
    funds: frozenset[str] | None,
    *,
    ccnl: str = _LOGISTICA,
    subsector: str | None = "artigianato",
    run: tuple[PayrollRun, date] = _JUNE,
    ended: date | None = None,
    weekly_hours: int | None = None,
    track: str | None = None,
) -> dict[str, Decimal]:
    hours = None if weekly_hours is None else WeeklyHours(Decimal(weekly_hours))
    contract: Apprentice | FixedTerm | Permanent
    if track is not None:
        contract = Apprentice(months_elapsed=5, track=track)
    else:
        contract = Permanent() if ended is None else FixedTerm()
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run[0],
            payment_date=run[1],
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=_LEVEL[ccnl] if track is None else _TRAINED[ccnl],
                contract_type=contract,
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
        name: i.amount
        for i in result.pay_items
        if (
            name := i.item_id.replace(f"_{run[0].run_id}", "").removeprefix(
                "allowance_"
            )
        ).startswith(("ebna", "sanarti", "ebilog", "sanilog", "tfr"))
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
    """11.65 to EBNA, 10.42 to SAN.ARTI., 0.37 and 1.04 on them to INPS alone."""
    assert _shares(_items(_PAID)) == {
        "ebna_er": Decimal("11.65"),
        "ebna_solidarity": Decimal("0.37"),
        "sanarti_er": Decimal("10.42"),
        "sanarti_solidarity": Decimal("1.04"),
    }


@pytest.mark.census("logistica-trasporto-confetra")
def test_ebna_is_whole_for_a_part_timer() -> None:
    """'dovuta per intero anche per i lavoratori con contratto part-time'."""
    assert _items(_PAID, weekly_hours=20)["ebna_er"] == Decimal("11.65")


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_firm_outside_the_bilateral_system_owes_thirteen_payments() -> None:
    """30.00 a month and in the 13th, nothing in the 14th."""
    monthly = _shares(_items(frozenset({"sanarti"})))
    thirteenth = _items(
        frozenset({"sanarti"}),
        run=(PayrollRun.thirteenth(2026, 12), date(2026, 12, 16)),
    )
    fourteenth = _items(
        frozenset({"sanarti"}),
        run=(PayrollRun.fourteenth(2026, 6), date(2026, 6, 26)),
    )

    assert monthly["ebna_element"] == Decimal("30.00")
    assert "ebna_er" not in monthly
    assert thirteenth["ebna_element"] == Decimal("30.00")
    assert "ebna_element" not in fourteenth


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
    """20 of 39 hours: 15.38 and 12.82."""
    items = _items(_NONE, weekly_hours=20)

    assert items["ebna_element"] == Decimal("15.38")
    assert items["sanarti_element"] == Decimal("12.82")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_elements_stay_out_of_the_tfr() -> None:
    """55.00 / 13.5 = 4.07 would accrue: the quota moves by the 0.50% only."""
    moved = _items(_NONE)["tfr"] - _items(_PAID)["tfr"]

    assert moved in {Decimal("-0.27"), Decimal("-0.28")}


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


@_BOTH
def test_the_other_firms_keep_sanilog_and_ebilog(ccnl: str) -> None:
    """No sub-sector stated: the main sector, 12.50 to Sanilog, 3.50 to Ebilog."""
    items = _items(frozenset({"ebilog"}), ccnl=ccnl, subsector=None)

    assert items["sanilog_er"] == Decimal("12.50")
    assert items["ebilog_er"] == Decimal("3.50")
    assert not [k for k in items if k.startswith(("ebna", "sanarti"))]


@_BOTH
def test_an_unknown_sub_sector_is_refused(ccnl: str) -> None:
    """The CCNL names the craft firms and the members of a cooperative."""
    named = r"expected one of \['artigianato', 'cooperazione_soci'\]"
    with pytest.raises(InvalidInputError, match=named):
        _items(_PAID, ccnl=ccnl, subsector="cooperazione")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_of_an_artisan_firm_are_in_ebna() -> None:
    """The section covers "tutte le imprese artigiane": 11.65, no Ebilog."""
    enrolled = _shares(_items(_PAID, ccnl=_TRAVEL))
    part_timer = _items(_PAID, ccnl=_TRAVEL, weekly_hours=20)

    assert enrolled["ebna_er"] == Decimal("11.65")
    assert part_timer["ebna_er"] == Decimal("11.65")
    assert not [k for k in enrolled if k.startswith("ebilog")]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_of_a_firm_outside_ebna() -> None:
    """30.00 a month and in the 13th, 15.38 at 20 of 39 hours, no TFR."""
    funds = frozenset({"sanarti"})
    whole = _items(funds, ccnl=_TRAVEL)
    part_timer = _items(funds, ccnl=_TRAVEL, weekly_hours=20)
    thirteenth = _items(
        funds, ccnl=_TRAVEL, run=(PayrollRun.thirteenth(2026, 12), date(2026, 12, 16))
    )

    assert whole["ebna_element"] == Decimal("30.00")
    assert part_timer["ebna_element"] == Decimal("15.38")
    assert thirteenth["ebna_element"] == Decimal("30.00")
    moved = whole["tfr"] - _items(_PAID, ccnl=_TRAVEL)["tfr"]
    assert moved in {Decimal("-0.15"), Decimal("-0.16")}


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_of_an_artisan_firm_are_in_sanarti() -> None:
    """10.42 and 1.04 for a fixed term of 12 months, nothing a day short."""
    year = _shares(_items(_PAID, ccnl=_TRAVEL, ended=date(2026, 12, 31)))
    short = _shares(_items(_PAID, ccnl=_TRAVEL, ended=date(2026, 12, 30)))

    assert year == {
        "ebna_er": Decimal("11.65"),
        "ebna_solidarity": Decimal("0.37"),
        "sanarti_er": Decimal("10.42"),
        "sanarti_solidarity": Decimal("1.04"),
    }
    assert short == {
        "ebna_er": Decimal("11.65"),
        "ebna_solidarity": Decimal("0.37"),
    }


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_drivers_not_enrolled_in_sanarti() -> None:
    """25.00 a month and on the tredicesima, 12.82 at 20 of 39 hours."""
    funds = frozenset({"ebna"})
    monthly = _shares(_items(funds, ccnl=_TRAVEL))
    part_timer = _items(funds, ccnl=_TRAVEL, weekly_hours=20)
    thirteenth = _items(
        funds, ccnl=_TRAVEL, run=(PayrollRun.thirteenth(2026, 12), date(2026, 12, 16))
    )

    assert monthly["sanarti_element"] == Decimal("25.00")
    assert "sanarti_er" not in monthly
    assert part_timer["sanarti_element"] == Decimal("12.82")
    assert thirteenth["sanarti_element"] == Decimal("25.00")


@pytest.mark.parametrize(
    ("ccnl", "track"),
    [(_LOGISTICA, "standard"), (_TRAVEL, "drivers_g_h")],
    ids=["staff", "drivers"],
)
def test_the_elements_of_an_apprentice_follow_the_percentage(
    ccnl: str, track: str
) -> None:
    """75% in the first year: 30 x 0.75 = 22.50 and 25 x 0.75 = 18.75."""
    items = _items(_NONE, ccnl=ccnl, track=track)

    assert items["ebna_element"] == Decimal("22.50")
    assert items["sanarti_element"] == Decimal("18.75")
