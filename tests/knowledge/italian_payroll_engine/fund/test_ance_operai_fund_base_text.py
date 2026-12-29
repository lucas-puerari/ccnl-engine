"""The pay the funds of the building operai are read on, and what replaces them.

CCNL edilizia industria, coordinated text of 2025, art. 24 (PDF pp. 30-31):
point 2 "Paga base oraria di fatto: Si intende la paga attribuita all'operaio
"ad personam" (minimo contrattuale più eventuale superminimo)"; point 3, for
artt. 29 and 36 among others, "paga base di fatto; ex indennità di contingenza;
indennità territoriale di settore" and, by piecework, "utile minimo contrattuale
di cottimo (8% di cui all'art. 13)".  Sanedil is on "minimo; contingenza; edr;
its" (verbale of 18 July 2018, p. 10).

March 2026, 176 hours, level 3: (8.40 + 3.00) x 176 = 2,006.40, plus the
Napoli ITS 1.439 x 176 = 253.26: 2,259.66.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.events import BilateralFundEvent, PieceworkEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 2)
_WORKER = "edilizia-ance 3 operaio"


def _element(code: str, monthly: str) -> tuple[IndividualElement, ...]:
    return (IndividualElement(code, Decimal(monthly), extra_months=False),)


@pytest.mark.parametrize(
    ("code", "monthly", "province", "expected"),
    [
        # 200 x 176 / 173 = 203.47 more: 2,463.13 x 1.875%, 0.375%, 0.22221%
        ("superminimo", "200", "IT-NA", ("46.18", "9.24", "5.47")),
        # 8% of 1,478.40 = 118.27, not the 203.47 paid: 2,377.93
        ("utile_cottimo", "200", "IT-NA", ("44.59", "8.92", "5.28")),
        # under the 8%, what is paid: 100 x 176 / 173 = 101.73: 2,361.39
        ("utile_cottimo", "100", "IT-NA", ("44.28", "8.86", "5.25")),
    ],
    ids=["superminimo", "profit_over_the_minimum", "profit_under_the_minimum"],
)
def test_the_funds_read_the_actual_pay(
    code: str, monthly: str, province: str, expected: tuple[str, str, str]
) -> None:
    """The Cassa Edile of the firm and of the worker, and the national quota."""
    result = building_payslip(
        _WORKER, hours=176, province=province, individual=_element(code, monthly)
    )
    paid = {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }
    codes = (
        "cassa_edile_contributi_er",
        "cassa_edile_contributi_emp",
        "quota_nazionale_emp",
    )
    assert tuple(paid[c] for c in codes) == tuple(map(Decimal, expected))
    # Sanedil: (2,259.66 + EDR 0.06 x 176) x 0.60%
    assert paid["sanedil_er"] == Decimal("13.62")


@pytest.mark.parametrize(
    ("province", "expected"),
    [
        # 13.41 x 176 = 2,360.16, + 203.47: 2,563.63 x 1.87% and 2.80%
        ("IT-AL", ("47.94", "71.78")),
        # 1.875% on 12.74 x 176 = 2,242.24 alone; 2.24% on 12.68 x 176 + 203.47
        ("IT-LE", ("42.04", "54.55")),
    ],
)
def test_the_cassa_and_the_ape_of_two_provinces(
    province: str, expected: tuple[str, str]
) -> None:
    """The words of the two provinces on the superminimo.

    Alessandria (contributi, note on "TOTALE 1"): "retribuzione imponibile del
    lavoratore (compresi eventuali superminimi)".  Lecce (CIPL 6 December
    2024, p. 5): the 2.25% on the "elementi della retribuzione del CCNL"; the
    A.P.E. (p. 6) on those of "punto 3 dell'articolo 24".
    """
    result = building_payslip(
        _WORKER, hours=176, province=province, individual=_element("superminimo", "200")
    )
    paid = {
        i.item_id.replace("_2026-03-regular", ""): i.amount for i in result.pay_items
    }
    found = (paid["cassa_edile_contributi_er"], paid["ape_er"])
    assert found == tuple(map(Decimal, expected))


@pytest.mark.parametrize("province", ["IT-BA", "IT-VI"])
def test_a_cassa_on_the_minimum_pay_leaves_the_superminimo_out(province: str) -> None:
    """Bari: "Retribuzioni orarie minime utili"; Vicenza: "paga base"."""
    without = building_payslip(_WORKER, hours=176, province=province)
    with_it = building_payslip(
        _WORKER, hours=176, province=province, individual=_element("superminimo", "200")
    )
    shares = [
        next(
            i.amount
            for i in r.pay_items
            if i.item_id.startswith("cassa_edile_contributi") and "_er" in i.item_id
        )
        for r in (without, with_it)
    ]
    assert shares[0] == shares[1]


@pytest.mark.parametrize(
    ("worker", "monthly", "least"),
    [
        # 1,452.56 x 8% = 116.2048
        (_WORKER, "116.19", "116.20"),
        (_WORKER, "116.20", None),
        # 1,452.56 x 5% = 72.628
        (f"{_WORKER} concottimista", "72.62", "72.63"),
        (f"{_WORKER} concottimista", "72.63", None),
        # discontinuous work has no minimum profit
        ("edilizia-ance D1 operaio", "10", None),
    ],
    ids=["under_8", "at_8", "helper_under_5", "helper_at_5", "discontinuous"],
)
def test_a_profit_under_the_minimum_is_said(
    worker: str, monthly: str, least: str | None
) -> None:
    """Art. 13 (PDF p. 16): 8% of the minimi, 5% for a concottimista."""
    result = building_payslip(
        worker, hours=176, individual=_element("utile_cottimo", monthly)
    )
    said = [n.message for n in result.notices if n.code == "piecework_below_minimum"]
    assert len(said) == (0 if least is None else 1)
    assert all(f"guarantees {least} at full time" in m for m in said)


def test_the_profit_is_not_an_event() -> None:
    """The 4.95% and the 18.5% are due on it: an event would leave them out."""
    event = PieceworkEvent(_DAY, hours=Decimal(8), profit=Decimal(10))
    with pytest.raises(InvalidInputError, match="'utile_cottimo'"):
        building_payslip(_WORKER, hours=176, events=(event,))


def _event(fund: str | None, *, in_share: bool = False) -> BilateralFundEvent:
    return BilateralFundEvent(
        _DAY, Decimal("5.10"), Decimal("5.10"), in_cassa_edile_share=in_share, fund=fund
    )


@pytest.mark.parametrize(
    ("fund", "charged"),
    [
        ("quota_nazionale", {"sanedil", "ape", "cassa_edile_contributi"}),
        ("sanedil", {"quota_nazionale", "ape", "cassa_edile_contributi"}),
        ("ape", {"quota_nazionale", "sanedil", "cassa_edile_contributi"}),
        # a quota of the territory: the national one stays
        ("quota_territoriale", {"quota_nazionale", "sanedil", "ape"}),
    ],
)
def test_a_fund_stated_as_an_event_is_not_charged_twice(
    fund: str, charged: set[str]
) -> None:
    """The event that names a fund of the run pays it alone."""
    result = building_payslip(
        _WORKER, hours=176, province="IT-NA", events=(_event(fund),)
    )
    paid = {
        i.item_id.split("_2026")[0] for i in result.pay_items if "evt0" not in i.item_id
    }
    assert charged <= paid
    assert fund not in paid
    assert sum(i.amount for i in result.pay_items if "evt0" in i.item_id) == Decimal(
        "10.20"
    )
    assert "bilateral_fund_event_unnamed" not in {n.code for n in result.notices}


def test_a_quota_without_a_name_is_refused() -> None:
    """Out of the 15% are the quote alone: this may be the one the run withholds."""
    with pytest.raises(MissingRequiredFactError, match="quota_nazionale"):
        building_payslip(_WORKER, hours=176, events=(_event(None),))


def test_an_event_without_a_name_is_said() -> None:
    """It may be on top of the funds, or one of them: a notice names them."""
    result = building_payslip(_WORKER, hours=176, events=(_event(None, in_share=True),))
    notice = next(n for n in result.notices if n.code == "bilateral_fund_event_unnamed")
    assert "sanedil, quota_nazionale" in notice.message
