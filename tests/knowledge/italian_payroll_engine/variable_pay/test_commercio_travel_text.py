"""Commercio: the diaria of art. 183 (2026 text, PDF p. 202) and its exceptions.

Art. 183 pays the personale on a mission "fatta eccezione per gli operatori
di vendita" a diaria "non inferiore al doppio della quota giornaliera della
retribuzione di fatto", a third less without a night away.  The operatori
di vendita have a diaria fissa agreed with them (Protocollo operatori di
vendita art. 11, PDF p. 496): none without its amount, with a notice.  The
agenti immobiliari (Protocollo FIMAA art. 2, PDF p. 525) are refunded
"secondo le norme contenute al Capo VII (Missione e Trasferimento)": the
same diaria, on the levels of art. 1 (quadri, 1° to 5°).  March 2026, a
day with a night away is twice the monthly retribuzione di fatto over 26:
level 4 (1257.46 + 524.22) x 2 / 26 = 137.05; level 2 (1701.04 + 532.54)
x 2 / 26 = 171.81.  Art. 183 c. 2-3 lowers it: "qualora non vi sia
pernottamento fuori sede la diaria verrà ridotta di un terzo" (137.05 x 2 / 3
= 91.37), and "Per le missioni di durata superiore al mese verrà corrisposta
una diaria ridotta del 10%. Analogamente si procederà quando le attribuzioni
del lavoratore comportino viaggi abituali" (137.05 x 0.9 = 123.35; a long
mission without the night 91.37 x 0.9 = 82.23).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_SLUG = "commercio-confcommercio"


def _daily(level: str, **changes: object) -> tuple[Decimal, set[str]]:
    result = _run(_trip(**changes), ccnl=(_SLUG, level))
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value, {issue.code for issue in result.issues}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "daily"),
    [("Q", "229.56"), ("2", "171.81"), ("4", "137.05"), ("5", "127.54")],
)
def test_the_agenti_immobiliari_take_the_diaria_of_art_183(
    level: str, daily: str
) -> None:
    """FIMAA arts. 1 and 2: their levels, the diaria of Capo VII."""
    amount, codes = _daily(level)

    assert amount == Decimal(daily)
    assert "travel_diaria_agreed" not in codes


@pytest.mark.census("commercio-confcommercio")
def test_the_fimaa_profiles_are_on_the_levels_of_the_ccnl() -> None:
    """FIMAA art. 1 adds profiles to quadri and levels 1 to 5, no new level."""
    codes = [level.code for level in load_ccnl(_SLUG).levels]

    assert {"Q", "1", "2", "3", "4", "5"} <= set(codes)
    assert not any("fimaa" in code.lower() for code in codes)


@pytest.mark.parametrize("level", ["OV1", "OV2"])
def test_the_operatori_di_vendita_take_their_agreed_diaria(level: str) -> None:
    """Art. 183 leaves them out: none without the agreed amount, with a notice."""
    unpriced, codes = _daily(level)
    priced, priced_codes = _daily(level, daily_amount=Decimal(60))

    assert unpriced == Decimal(0)
    assert "travel_diaria_agreed" in codes
    assert priced == Decimal(60)
    assert "travel_diaria_agreed" not in priced_codes


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "137.05"),
        ({"overnight": False}, "91.37"),
        ({"habitual_travel": True}, "123.35"),
        ({"mission_over_month": True, "overnight": False}, "82.23"),
    ],
    ids=["night-away", "no-night", "habitual", "long-no-night"],
)
def test_the_diaria_of_art_183_and_its_discounts(
    changes: dict[str, object], daily: str
) -> None:
    """Twice the daily pay; a third less without the night, 10% less if long."""
    amount, _ = _daily("4", **changes)

    assert amount == Decimal(daily)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("changes", "daily"),
    [
        ({}, "137.05"),
        ({"dependants": 1, "dependent_children": 2}, "438.56"),
        ({"dependent_children": 1, "overnight": False}, "146.19"),
    ],
    ids=["not-capofamiglia", "capofamiglia", "child-no-night"],
)
def test_the_transfer_diaria_of_art_186(changes: dict[str, object], daily: str) -> None:
    """Art. 186 (PDF p. 204): a diaria each, three fifths for a child.

    "una diaria nella misura fissata per il personale in missione temporanea,
    per sé e per ciascun convivente a carico; per i figli conviventi a carico
    la diaria è ridotta a tre quinti": 137.05 x 2 + 82.23 x 2 = 438.56;
    without the night 91.37 + 54.82 = 146.19.
    """
    amount, _ = _daily("4", relocation=True, **changes)

    assert amount == Decimal(daily)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("changes", "amount"),
    [
        ({}, "600.00"),
        ({"dependants": 1}, "1200.00"),
        ({"dependants": 1, "dependent_children": 2}, "1320.00"),
        ({"dependent_children": 1}, "1260.00"),
    ],
    ids=["alone", "family", "family-two-children", "one-child"],
)
def test_the_operatore_transferred_takes_days_of_diaria(
    changes: dict[str, object], amount: str
) -> None:
    """Protocollo operatori di vendita art. 10 (PDF p. 495), diaria fissa 60.

    "È dovuta inoltre la diaria per giorni 10 all'Operatore di Vendita celibe
    o senza congiunti conviventi a carico e per giorni 20 oltre un giorno per
    ogni figlio a carico all'Operatore di Vendita con famiglia": 10 x 60 =
    600; 20 x 60 = 1200; (20 + 2) x 60 = 1320; (20 + 1) x 60 = 1260.  The
    event's two days give way, no diaria of art. 186 for the family.
    """
    result = _run(
        _trip(relocation=True, daily_amount=Decimal(60), **changes),
        ccnl=(_SLUG, "OV1"),
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance" and d.rule == "travel_allowance"
    )

    assert decision.inputs["daily_amount"] == Decimal(60)
    assert Decimal(decision.inputs["exempt_amount"]) * 2 == Decimal(amount)
