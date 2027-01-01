"""An apprentice takes the percentage of an element of the apprentice base.

Edilizia PMI Confapi Aniem Art. 94 G: 'La retribuzione dell'apprendista è
determinata mediante l'applicazione delle percentuali sottoindicate sul
minimo di paga, indennità di contingenza, indennità territoriale di
settore. E.V.R.' (maintainer decision of 2026-12-07: the EVR is in the
apprentice base).  An element stated with ``apprenticeship_pct`` takes the
apprentice percentage; one without is paid in full.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.second_level.rules import (
    with_second_level_elements,
)
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement

_DAY = date(2026, 3, 1)


def _added(element: SecondLevelElement) -> bool:
    ccnl = with_second_level_elements(
        load_ccnl("edilizia-pmi-confapi-aniem"), "2", (element,), _DAY
    )
    (allowance,) = [
        a for a in ccnl.level_by_code("2").fixed_allowances if a.code == element.code
    ]
    return allowance.apprenticeship_pct_relevant


def test_the_element_carries_its_apprentice_share() -> None:
    """The EVR of Art. 94 G takes the percentage; an element by default does not."""
    evr = SecondLevelElement(
        "evr",
        Decimal(40),
        SecondLevelAgreement.COMPANY,
        _DAY,
        extra_months=False,
        tfr_relevant=False,
        apprenticeship_pct=True,
    )
    plain = SecondLevelElement(
        "premio", Decimal(40), SecondLevelAgreement.COMPANY, _DAY
    )

    assert _added(evr) is True
    assert _added(plain) is False
