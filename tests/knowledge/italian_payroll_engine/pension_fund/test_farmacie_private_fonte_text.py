"""Farmacie private art. 81 (PDF p. 29), Fon.Te. after six months of service.

"1,05 % a carico del datore di lavoro ed allo 0,55 % a carico del lavoratore",
"un importo una tantum di € 8,00 ed il dipendente di € 2,00".  "Tale
contribuzione riguarda i dipendenti che abbiano superato un'anzianità di
servizio continuativa di almeno sei mesi": hired on 1 January 2026, nothing
through June, due from July.  The farmacie rurali sussidiate have the same
article.

Amounts: employer, worker, solidarity 10% of the employer part.  Farmacie
private level 2: 1215.92 + 521.63 + 10.33 = 1747.88; 18.35, 9.61, 1.84; with
the fee 26.35, 11.61, 2.64.  Farmacie rurali level 2: 1167.28 + 531.96 =
1699.24; 17.84, 9.35, 1.78; with the fee 25.84, 11.35, 2.58.
"""

from __future__ import annotations

from datetime import date

import pytest

from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

_JOINED = date(2026, 3, 10)
_FONTE = ("FONTE", "0.0055")
_PRIVATE = ("farmacie-private-h121", "2", _FONTE)
_RURALI = ("farmacie-rurali-sussidiate-h121", "2", _FONTE)
_NOTHING = shares("0", "0", "0")


@pytest.mark.census("farmacie-private-h121")
def test_the_private_pharmacies_from_the_seventh_month() -> None:
    """Joined in March: nothing in June, the fee and the rates in July."""
    assert posted(member_run(*_PRIVATE, 6, _JOINED)) == _NOTHING
    assert posted(member_run(*_PRIVATE, 7, _JOINED)) == shares("26.35", "11.61", "2.64")
    assert posted(member_run(*_PRIVATE, 8, _JOINED)) == shares("18.35", "9.61", "1.84")


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
def test_the_rural_pharmacies_from_the_seventh_month() -> None:
    """Joined in March: nothing in June, the fee and the rates in July."""
    assert posted(member_run(*_RURALI, 6, _JOINED)) == _NOTHING
    assert posted(member_run(*_RURALI, 7, _JOINED)) == shares("25.84", "11.35", "2.58")
    assert posted(member_run(*_RURALI, 8, _JOINED)) == shares("17.84", "9.35", "1.78")


@pytest.mark.census("farmacie-private-h121")
def test_a_worker_long_in_service_owes_from_the_joining() -> None:
    """In service since 2024, joined in March: the fee and the rates in March."""
    long_ago = date(2024, 5, 2)
    march = member_run(*_PRIVATE, 3, _JOINED, hired=long_ago)
    assert posted(march) == shares("26.35", "11.61", "2.64")


@pytest.mark.census("farmacie-private-h121")
def test_an_apprentice_has_the_same_conditions() -> None:
    """Allegato II, lettera N (p. 39): the same rates and the same wait.

    Destination level 4, first year paid two levels below: 807.81 + 509.11 +
    10.33 = 1327.25; 1.05% 13.94, 0.55% 7.30, 1.39.
    """
    apprentice = ("farmacie-private-h121", "4", _FONTE)
    june = member_run(*apprentice, 6, _JOINED, apprentice=True)
    august = member_run(*apprentice, 8, _JOINED, apprentice=True)
    assert posted(june) == _NOTHING
    assert posted(august) == shares("13.94", "7.30", "1.39")
