"""An apprentice paid on another level keeps the elements of the run.

Sistemazioni idraulico-forestali operai art. 7 (FLAI text 2021-2024, pp.
31-33): the apprentice to O2 is paid at O1 for 20 months.  The salario
integrativo regionale of the employer (169.00, every level), the worker's
individual elements and the provincial allowances belong to the level the
chain is built on, not only to the destination: O1 1325.73 + 169.00 =
1494.73 (O1 qualified with the same element), then O2 1436.16 + 169.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
    UnderClassificationPeriod,
)
from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.rules import (
    with_individual_elements,
)
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.compensation.second_level.rules import (
    with_second_level_elements,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    Apprentice,
    IndividualElement,
)
from italian_payroll_engine.territorial.rules import with_territorial_elements
from tests.unit.italian_payroll_engine.territorial.builders import (
    FAMILY,
    element,
    its,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_HIRED = date(2026, 1, 1)


_SEPTEMBER = date(2026, 9, 1)


def test_the_midpoint_pays_a_flat_element_whole() -> None:
    """Federlegno AE4, month 30: (AE3 + AE4) / 2 = 2234.26, + 40.00 whole."""
    flat = SecondLevelElement(
        "premio", Decimal(40), SecondLevelAgreement.COMPANY, _HIRED
    )
    ccnl = with_second_level_elements(
        load_ccnl("legno-arredamento-federlegno"), "AE4", (flat,), _SEPTEMBER
    )
    chain, _, pay_level = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("AE4"),
        Apprentice(months_elapsed=30),
        count=1,
        roles=frozenset(),
        as_of=_SEPTEMBER,
    )
    assert pay_level == "AE3"
    assert chain.base + chain.allowances_total == Decimal("2274.26")
    assert {a.code: v for a, v in chain.allowances}["premio"] == Decimal(40)


def test_the_midpoint_averages_an_individual_element_whole() -> None:
    """The worker's own 60.00 on both levels: paid whole, 2209.26 + 60.00.

    It absorbs the guarantee element of 25.00 (2020 art. 39.2).
    """
    ccnl = with_individual_elements(
        load_ccnl("legno-arredamento-federlegno"),
        "AE4",
        (IndividualElement("ad_personam", Decimal(60)),),
        _SEPTEMBER,
    )
    chain, _, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("AE4"),
        Apprentice(months_elapsed=30),
        count=1,
        roles=frozenset(),
        as_of=_SEPTEMBER,
    )
    assert chain.base + chain.allowances_total == Decimal("2269.26")


_MARCH = date(2026, 3, 1)


def _edilizia_underclass() -> CCNL:
    """Edilizia ANCE with a test track: the apprentice to 2 paid at 1.

    Returns:
        The CCNL with the provincial family of the test tables.
    """
    ccnl = load_ccnl("edilizia-ance")
    track = ApprenticeshipUnderClassification(
        name="test_underclass",
        destination_levels=("2",),
        periods=(
            UnderClassificationPeriod(months_from=0, months_until=12, levels_below=1),
            UnderClassificationPeriod(
                months_from=12, months_until=None, levels_below=0
            ),
        ),
    )
    meta = ccnl.meta.model_copy(update={"territorial_family": FAMILY})
    return ccnl.model_copy(update={"meta": meta, "apprenticeship": (track,)})


def test_the_underclass_apprentice_takes_the_provincial_amount_of_its_level() -> None:
    """The EVR of the table: 30.00 at level 1, 45.00 at level 2.

    The apprentice to 2 paid at 1 gets the 30.00 of level 1; the level 2
    keeps its 45.00, the run's daily and fund elements stay those of the
    destination.
    """
    evr = element(
        "evr",
        "monthly_allowance",
        amount_by_level={"1": series("30.00"), "2": series("45.00")},
    )
    outcome = with_territorial_elements(
        _edilizia_underclass(),
        (table(its(), evr),),
        "IT-MO",
        WorkerCategory.OPERAIO,
        "2",
        _MARCH,
    )
    ccnl = outcome.ccnl
    chain, _, pay_level = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("2"),
        Apprentice(months_elapsed=0),
        count=1,
        roles=frozenset(),
        as_of=_MARCH,
        worker_category=WorkerCategory.OPERAIO,
    )
    assert pay_level == "1"
    paid = {a.code: v for a, v in chain.allowances}
    assert paid["evr"] == Decimal("30.00")
    hourly = {a.code: a.hourly for a, _ in chain.allowances}["its"]
    assert hourly is not None
    assert hourly.value_at(_MARCH) == Decimal("1.00")
    level_two = {a.code: a for a in ccnl.level_by_code("2").fixed_allowances}
    assert level_two["evr"].monthly.value_at(_MARCH) == Decimal("45.00")


@pytest.mark.parametrize(("reference", "hourly"), [(None, "1.20"), ("1", "1.00")])
def test_a_percentage_apprentice_takes_the_allowance_of_its_chain_level(
    reference: str | None, hourly: str
) -> None:
    """Edilizia ANCE standard track to level 2: the ITS of the level paid.

    The destination's 1.20 without a reference level; with a reference
    level 1 (test track) the chain of level 1 holds its 1.00, not nothing.
    """
    ccnl = load_ccnl("edilizia-ance")
    tracks = tuple(
        t.model_copy(update={"reference_level": reference})
        if t.name == "standard"
        else t
        for t in ccnl.apprenticeship
    )
    meta = ccnl.meta.model_copy(update={"territorial_family": FAMILY})
    ccnl = with_territorial_elements(
        ccnl.model_copy(update={"meta": meta, "apprenticeship": tracks}),
        (table(its()),),
        "IT-MO",
        WorkerCategory.OPERAIO,
        "2",
        _MARCH,
    ).ccnl
    chain, pct, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("2"),
        Apprentice(months_elapsed=0, track="standard"),
        count=1,
        roles=frozenset(),
        as_of=_MARCH,
        worker_category=WorkerCategory.OPERAIO,
    )
    assert pct is not None
    paid = {a.code: a.hourly for a, _ in chain.allowances}["its"]
    assert paid is not None
    assert paid.value_at(_MARCH) == Decimal(hourly)
