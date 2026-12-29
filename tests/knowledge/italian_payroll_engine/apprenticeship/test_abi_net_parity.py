"""The ABI apprentice coefficient follows the INPS rates of every year.

CCNL ABI art. 36 c. 1: from the 19th month the apprentice is paid the
tabellare "corrispondente, al netto, a quello del livello retributivo al
cui conseguimento è finalizzato il contratto".  With the same taxable pay
the IRPEF is the same, so the gross is the destination tabellare times
(1 - worker rate - solidarity) / (1 - apprentice rate - solidarity): 9.19%
for the credito (contribution/<year>/credito.json), 5.84% for the
apprentice (INPS circ. 108/2018 par. 3.3), 0.067% of the Fondo di
solidarietà for both: (1 - 0.0919 - 0.00067) / (1 - 0.0584 - 0.00067) =
0.90743 / 0.94093 = 0.964397.

The bundle holds the coefficient as a period percentage; this test
recomputes it from the contribution file of each year bundled, so a
change of rate cannot leave it stale.  Computing it in the engine would
make the apprentice chain depend on the sector contribution files, the
INPS tier of the employer and the solidarity fund for one CCNL; the test
keeps the data simple and still fails the first year the rates move.
"""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from importlib.resources import files
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from importlib.resources.abc import Traversable

_CONTRIBUTION = files("italian_payroll_engine.knowledge").joinpath("contribution")
_YEARS = sorted(
    (
        entry
        for entry in _CONTRIBUTION.iterdir()
        if entry.joinpath("credito.json").is_file()
    ),
    key=lambda entry: entry.name,
)
_EXTRA_MONTHS = 13


def _credito(year: Traversable) -> dict[str, object]:
    data: dict[str, object] = json.loads(year.joinpath("credito.json").read_text())
    return data


def _coefficient(worker: Decimal, apprentice: Decimal, solidarity: Decimal) -> Decimal:
    net = (1 - worker - solidarity) / (1 - apprentice - solidarity)
    return net.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)


def test_every_bundled_year_is_checked() -> None:
    """2026 and 2027 at least: a missing directory would empty the check."""
    assert {"2026", "2027"} <= {year.name for year in _YEARS}


@pytest.mark.parametrize("year", _YEARS, ids=lambda year: year.name)
def test_the_coefficient_gives_the_net_of_the_destination(year: Traversable) -> None:
    """The percentage of the 19th month on equals the net parity of the year."""
    ccnl = load_ccnl("bancari-abi")
    (track,) = ccnl.apprenticeship
    assert isinstance(track, ApprenticeshipUnderClassification)
    percentage = track.periods[1].percentage
    data = _credito(year)
    inps = data["inps"]
    apprentice = data["apprentice"]
    assert isinstance(inps, dict)
    assert isinstance(apprentice, dict)
    (tier,) = inps["employee_tiers"]
    fund = ccnl.parameters.solidarity_fund
    assert fund is not None
    assert fund.employee_rate is not None
    expected = _coefficient(
        Decimal(tier["rate"]), Decimal(apprentice["employee_rate"]), fund.employee_rate
    )
    assert percentage == expected, (
        f"bancari-abi apprentice percentage {percentage} != net parity {expected} "
        f"of contribution/{year.name}/credito.json: add a dated period"
    )


def test_the_2026_coefficient_by_hand() -> None:
    """0.90743 / 0.94093 = 0.96439692...: 0.964397."""
    assert _coefficient(
        Decimal("0.0919"), Decimal("0.0584"), Decimal("0.00067")
    ) == Decimal("0.964397")


@pytest.mark.parametrize("year", _YEARS, ids=lambda year: year.name)
def test_no_destination_reaches_the_additional_one_percent(year: Traversable) -> None:
    """The coefficient leaves out the 1% above the first band (D.L. 384/1992).

    The highest 3a area tabellare times 13 stays below the annual threshold
    of the year, so the qualified worker of the parity owes no 1% on it.
    """
    ccnl = load_ccnl("bancari-abi")
    (track,) = ccnl.apprenticeship
    inps = _credito(year)["inps"]
    assert isinstance(inps, dict)
    threshold = Decimal(inps["employee_additional"]["annual_threshold"])
    highest = max(
        period.value
        for code in track.destination_levels
        for period in ccnl.level_by_code(code).base_salary.periods
        if period.value is not None
    )
    assert highest * _EXTRA_MONTHS < threshold
